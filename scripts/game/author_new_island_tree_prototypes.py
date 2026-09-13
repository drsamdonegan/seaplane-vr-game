"""Author island-only fine-leaf prototypes through the connected Blender MCP.

This prepares assets, never placement. The original coastal tree and home canopy
are read-only sources. All LODs are fitted together about the unchanged root origin.
"""
from pathlib import Path
import hashlib
import json
import math

import bpy
import bmesh
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / 'scripts/game/new_island_tree_prototypes.json'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def mesh_arrays(mesh):
    assert mesh.uv_layers.active, mesh.name
    return {
        'vertices': [tuple(v.co) for v in mesh.vertices],
        'faces': [tuple(f.vertices) for f in mesh.polygons],
        'roles': [f.material_index for f in mesh.polygons],
        'uvs': [[tuple(mesh.uv_layers.active.data[i].uv) for i in f.loop_indices]
                for f in mesh.polygons],
    }


def append_arrays(target, source):
    offset = len(target['vertices'])
    target['vertices'].extend(source['vertices'])
    target['faces'].extend(tuple(i + offset for i in f) for f in source['faces'])
    target['roles'].extend(source['roles'])
    target['uvs'].extend(source['uvs'])


def wood_role(source, role, ratio, min_length=0):
    obj = source.copy()
    obj.data = source.data.copy()
    bpy.context.scene.collection.objects.link(obj)
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index != role], context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    if min_length:
        seen, discard = set(), []
        for vertex in bm.verts:
            if vertex in seen:
                continue
            stack, component = [vertex], []
            seen.add(vertex)
            while stack:
                vertex = stack.pop()
                component.append(vertex)
                for edge in vertex.link_edges:
                    other = edge.other_vert(vertex)
                    if other not in seen:
                        seen.add(other)
                        stack.append(other)
            points = np.asarray([tuple(v.co) for v in component])
            if np.linalg.norm(points.max(0) - points.min(0)) < min_length:
                discard.extend(component)
        bmesh.ops.delete(bm, geom=discard, context='VERTS')
    bm.to_mesh(obj.data)
    bm.free()
    if ratio < 1:
        bpy.ops.object.select_all(action='DESELECT')
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        mod = obj.modifiers.new('Branch reduction only', 'DECIMATE')
        mod.ratio = ratio
        bpy.ops.object.modifier_apply(modifier=mod.name)
    result = mesh_arrays(obj.data)
    data = obj.data
    bpy.data.objects.remove(obj, do_unlink=True)
    bpy.data.meshes.remove(data)
    assert result['faces'] and set(result['roles']) == {role}
    return result


def deform(vertices, variant):
    xyz = np.asarray(vertices, dtype=np.float64).copy()
    height = np.maximum(xyz[:, 2], 0) / 5.012
    angle = np.radians(variant['rotation_deg'] + variant['twist_deg'] * height**1.6)
    x, y = xyz[:, 0].copy(), xyz[:, 1].copy()
    xyz[:, 0] = x * np.cos(angle) - y * np.sin(angle) + variant['lean_m'][0] * height**2
    xyz[:, 1] = x * np.sin(angle) + y * np.cos(angle) + variant['lean_m'][1] * height**2
    return xyz


def main(config_path=CONFIG):
    config_path = Path(config_path)
    cfg = json.loads(config_path.read_text(encoding='utf-8-sig'))
    source_path = ROOT / cfg['source_blend']
    assert Path(bpy.data.filepath).resolve() == source_path.resolve() and not bpy.data.is_dirty
    assert sha(source_path) == cfg['source_sha256']
    placement = json.loads((ROOT / cfg['placement_recipe']).read_text(encoding='utf-8'))
    old = {p['name']: p for p in placement['prototypes']}
    out = ROOT / cfg['source_directory']
    assert not out.exists(), 'Preserve earlier prototype revisions'
    out.mkdir(parents=True)
    (out / 'authoring-config.json').write_bytes(config_path.read_bytes())
    (out / 'authoring-script.py').write_bytes(Path(__file__).read_bytes())
    sources = [bpy.data.objects['SM_CoastalTree_01' + (f'_LOD{i}' if i else '')] for i in range(4)]
    materials = list(sources[0].data.materials)
    assert [m.name for m in materials] == ['island_tree_01', 'island_tree_01_leaves', 'island_tree_01_branches']
    image_sources = []
    for image in bpy.data.images:
        if image.source != 'FILE':
            continue
        path = Path(bpy.path.abspath(image.filepath)).resolve()
        assert path.is_file(), path
        image_sources.append({'name': image.name, 'path': str(path.relative_to(ROOT)), 'sha256': sha(path)})
        image.filepath = str(path)
    # Source materials already have masked leaf shading. Keep their original UVs.
    leaf_mesh = sources[0].data
    leaves = []
    for face in leaf_mesh.polygons:
        if face.material_index == 1:
            assert len(face.vertices) == 4
            leaves.append((np.asarray([tuple(leaf_mesh.vertices[i].co) for i in face.vertices]),
                           [tuple(leaf_mesh.uv_layers.active.data[i].uv) for i in face.loop_indices]))
    assert len(leaves) == 44168
    templates = []
    for lod, source in enumerate(sources):
        data = wood_role(source, 0, 1.0)  # Never decimate away the far trunk.
        branch_source = sources[0] if 'branch_min_length_m' in cfg else source
        append_arrays(data, wood_role(branch_source, 2, cfg['branch_reduction'][lod],
                                     cfg.get('branch_min_length_m', [0]*4)[lod]))
        for index, (xyz, uv) in enumerate(leaves):
            if ((index * 2654435761) & 0xffffffff) % cfg['leaf_stride'][lod]:
                continue
            xyz = xyz.mean(0) + (xyz - xyz.mean(0)) * cfg['leaf_size'][lod]
            n = len(data['vertices'])
            data['vertices'].extend(xyz.tolist())
            data['faces'].append(tuple(range(n, n + 4)))
            data['roles'].append(1)
            data['uvs'].append(uv)
        templates.append(data)
    made, rows = [], []
    for variant in cfg['variants']:
        points = [deform(t['vertices'], variant) for t in templates]
        bounds = np.asarray(old[variant['replaces']]['bounds_cm'])
        # Convert both endpoints to Blender metres, including the Y handedness.
        target = bounds * [0.01, -0.01, 0.01]
        target_low, target_high = target.min(0), target.max(0)
        all_points = np.concatenate(points)
        low, high = all_points.min(0), all_points.max(0)
        scales = np.minimum(target_low / low, target_high / high) * cfg['bounds_margin']
        # Below-ground vertices need a different Z scale to keep the root fixed.
        scales[2] = target_high[2] / high[2] * cfg['bounds_margin']
        negative_z_scale = target_low[2] / low[2] * cfg['bounds_margin']
        for lod, (data, xyz) in enumerate(zip(templates, points)):
            negative = xyz[:, 2] < 0
            xyz *= scales
            xyz[negative, 2] *= negative_z_scale / scales[2]
            name = variant['name'] + (f'_LOD{lod}' if lod else '')
            mesh = bpy.data.meshes.new(name)
            mesh.from_pydata(xyz.tolist(), [], data['faces'])
            for mat in materials:
                mesh.materials.append(mat)
            uv = mesh.uv_layers.new(name='UVMap')
            for face, role, tex in zip(mesh.polygons, data['roles'], data['uvs']):
                face.material_index = role
                face.use_smooth = role != 1
                for index, value in zip(face.loop_indices, tex):
                    uv.data[index].uv = value
            mesh.update()
            mesh.calc_loop_triangles()
            obj = bpy.data.objects.new(name, mesh)
            bpy.context.scene.collection.objects.link(obj)
            obj['island_feature'] = cfg['feature_id']
            obj['source_prototype'] = variant['replaces']
            obj['lod'] = lod
            obj.hide_render = bool(lod)
            cm = np.asarray([tuple(v.co) for v in mesh.vertices]) * [100, -100, 100]
            assert np.all(cm.min(0) >= bounds[0] - 0.001) and np.all(cm.max(0) <= bounds[1] + 0.001)
            roles = {str(i): sum(t.material_index == i for t in mesh.loop_triangles) for i in range(3)}
            assert all(roles.values())
            rows.append({'name': name, 'replaces': variant['replaces'], 'lod': lod,
                         'triangles': len(mesh.loop_triangles), 'triangles_per_material': roles,
                         'vertices': len(mesh.vertices), 'leaf_cards': data['roles'].count(1),
                         'uv_loops': len(uv.data), 'bounds_unreal_cm': [cm.min(0).tolist(), cm.max(0).tolist()],
                         'allowed_bounds_cm': bounds.tolist(), 'origin': [0, 0, 0]})
            made.append(obj)
    for obj in list(bpy.data.objects):
        if obj not in made:
            bpy.data.objects.remove(obj, do_unlink=True)
    for image in bpy.data.images:
        if image.source == 'FILE':
            image.filepath = bpy.path.relpath(image.filepath, start=str(out))
    bpy.context.scene.unit_settings.system = 'METRIC'
    bpy.context.scene.unit_settings.scale_length = 1
    dest = out / cfg['blend_name']
    bpy.ops.wm.save_as_mainfile(filepath=str(dest), relative_remap=False)
    result = {'result': 'ISLAND02_TREE_PROTOTYPES_SAVED', 'source_sha256': sha(source_path),
              'recipe_sha256': sha(config_path), 'author_sha256': sha(__file__),
              'blend_sha256': sha(dest), 'source_leaf_cards': len(leaves),
              'textures': image_sources, 'lods': rows, 'runtime_rollout': False, 'AAA_accepted': False}
    (out / 'manifest.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    assert sha(source_path) == cfg['source_sha256']
    bpy.ops.wm.open_mainfile(filepath=str(dest), use_scripts=False)
    return result
