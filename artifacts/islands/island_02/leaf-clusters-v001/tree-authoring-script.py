"""Assemble a volumetric, atlas-backed crown on the inspected existing crown lobes."""
from pathlib import Path
import importlib.util
import json
import math

import bpy
import numpy as np
from mathutils import Vector, Quaternion

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('cluster_atlas_author', ROOT/'scripts/game/author_new_island_leaf_clusters.py')
A = importlib.util.module_from_spec(spec)
spec.loader.exec_module(A)


def lobes(mesh):
    parent = list(range(len(mesh.vertices)))
    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    for edge in mesh.edges:
        a, b = map(find, edge.vertices)
        parent[b] = a
    groups = {}
    for vertex in mesh.vertices:
        groups.setdefault(find(vertex.index), []).append(vertex.index)
    result = []
    for key, ids in groups.items():
        faces = [f for f in mesh.polygons if find(f.vertices[0]) == key]
        if len(ids) != 42 or any(f.material_index == 1 for f in faces):
            continue
        xyz = np.asarray([tuple(mesh.vertices[i].co) for i in ids])
        result.append(dict(center=(xyz.min(0)+xyz.max(0))*0.5, radius=(xyz.max(0)-xyz.min(0))*0.5,
                           role=faces[0].material_index))
    assert len(result) == 51
    return result


def leaf_material(name, base, normal, alpha, tint):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    nodes.clear()
    output = nodes.new('ShaderNodeOutputMaterial')
    bsdf = nodes.new('ShaderNodeBsdfPrincipled')
    links.new(bsdf.outputs['BSDF'], output.inputs['Surface'])
    tex = nodes.new('ShaderNodeTexImage')
    tex.image = base
    gain = nodes.new('ShaderNodeMixRGB')
    gain.blend_type = 'MULTIPLY'
    gain.inputs[0].default_value = 1
    gain.inputs[2].default_value = tint
    links.new(tex.outputs['Color'], gain.inputs[1])
    links.new(gain.outputs[0], bsdf.inputs['Base Color'])
    if alpha:
        mask = nodes.new('ShaderNodeTexImage')
        mask.image = alpha
        links.new(mask.outputs['Color'], bsdf.inputs['Alpha'])
    else:
        links.new(tex.outputs['Alpha'], bsdf.inputs['Alpha'])
    tex_normal = nodes.new('ShaderNodeTexImage')
    tex_normal.image = normal
    normal_map = nodes.new('ShaderNodeNormalMap')
    links.new(tex_normal.outputs['Color'], normal_map.inputs['Color'])
    links.new(normal_map.outputs['Normal'], bsdf.inputs['Normal'])
    bsdf.inputs['Roughness'].default_value = .85
    bsdf.inputs['Specular IOR Level'].default_value = .15
    bsdf.inputs['IOR'].default_value = 1.4
    return mat


def append_wood(data, mesh):
    mesh.calc_loop_triangles()
    for face in mesh.polygons:
        if face.material_index != 0:
            continue
        A.append_face(data, [tuple(mesh.vertices[i].co) for i in face.vertices],
            [tuple(mesh.corner_normals[i].vector) for i in face.loop_indices],
            [tuple(mesh.uv_layers.active.data[i].uv) for i in face.loop_indices], 0)


def frame(normal, angle=0):
    n = Vector(normal).normalized()
    u = n.cross(Vector((0, 0, 1)) if abs(n.z) < .9 else Vector((0, 1, 0))).normalized()
    u = Quaternion(n, angle) @ u
    return np.array(u), np.array(n.cross(u).normalized()), np.array(n)


def card(data, lobe, normal, angle, tile, bend):
    u, v, n = frame(normal, angle)
    center, radius = lobe['center'], lobe['radius']
    count = 8
    # Octagonal contour omits transparent square corners. UV padding is baked.
    ring = np.array([[math.cos(i*math.tau/count), math.sin(i*math.tau/count)] for i in range(count)])
    directions = ring[:, 0, None]*u + ring[:, 1, None]*v
    xyz = np.vstack([center+n*bend, center+directions*radius])
    normals = np.vstack([n, n+directions*bend]) / radius
    normals /= np.linalg.norm(normals, axis=1)[:, None]
    uv_center = np.array([tile%2*.5+.25, tile//2*.5+.25])
    uv = np.vstack([uv_center, uv_center+ring*.235])
    for i in range(count):
        ids = [0, i+1, (i+1)%count+1]
        A.append_face(data, xyz[ids], normals[ids], uv[ids], 1)


def main():
    cfg = A.settings()
    out = ROOT/cfg['source_directory']
    atlas_manifest = json.loads((out/'atlas-manifest.json').read_text())
    assert Path(bpy.data.filepath).resolve() == (out/'LeafClusterAtlasSource.blend').resolve() and not bpy.data.is_dirty
    assert A.sha(out/'LeafClusterAtlasSource.blend') == atlas_manifest['atlas_source_sha256']
    assert A.sha(A.CONFIG) == atlas_manifest['recipe_sha256']
    dest = out/cfg['blend_name']
    assert not dest.exists()
    for row in atlas_manifest['maps']:
        assert A.sha(out/row['file']) == row['sha256']
    source = ROOT/cfg['source_blend']
    guide_source = ROOT/cfg['guide_blend']
    assert A.sha(source) == cfg['source_sha256'] and A.sha(guide_source) == cfg['guide_sha256']
    source_names = [cfg['source_object']+(f'_LOD{i}' if i else '') for i in (0, 2, 3)]
    with bpy.data.libraries.load(str(source), link=False) as (available, selected):
        assert all(name in available.objects for name in source_names)
        selected.objects = source_names
    sources = {obj.name: obj for obj in selected.objects}
    with bpy.data.libraries.load(str(guide_source), link=False) as (available, selected):
        selected.objects = [cfg['guide_object']]
    guide = selected.objects[0]
    canopy = lobes(guide.data)
    templates = A.leaf_templates(sources[cfg['source_object']].data)
    for image in bpy.data.images:
        if image.source == 'FILE':
            image.filepath = str(Path(bpy.path.abspath(image.filepath)).resolve())
            assert Path(image.filepath).is_file(), image.filepath
    albedo = bpy.data.images.load(str(out/'LeafCluster_ALBEDO.png'), check_existing=True)
    normal = bpy.data.images.load(str(out/'LeafCluster_NORMAL.png'), check_existing=True)
    normal.colorspace_settings.name = 'Non-Color'
    crown = cfg['crown']
    material = leaf_material('Island02_LeafClusters', albedo, normal, None, crown['leaf_tint'])
    fine_material = leaf_material('Island02_IndividualLeaves', bpy.data.images['island_tree_02_leaves_diff.png'],
        bpy.data.images['island_tree_02_leaves_nor_gl.png'], bpy.data.images['island_tree_02_leaves_alpha.png'], crown['leaf_tint'])
    materials = [sources[cfg['source_object']].data.materials[0], material, fine_material]
    placement = json.loads((ROOT/cfg['placement_recipe']).read_text())
    variant = cfg['variants'][0]
    allowed = np.asarray(next(p for p in placement['prototypes'] if p['name'] == variant['replaces'])['bounds_cm'])
    made, rows = [], []
    golden = math.pi*(3-math.sqrt(5))
    for lod in range(4):
        data = A.empty()
        wood = sources[cfg['source_object']+f'_LOD{crown["wood_source_lod"][lod]}'].data
        append_wood(data, wood)
        for j, lobe in enumerate(canopy):
            count = crown['core_cards_per_lobe'][lod]
            for k in range(count):
                z = 1-2*(k+.5)/count
                direction = [math.sqrt(1-z*z)*math.cos(k*golden+j), math.sqrt(1-z*z)*math.sin(k*golden+j), z]
                card(data, lobe, direction, j*golden+k*1.11, (j+k)%4, crown['card_bend_m'][lod])
            for k in range(crown['fine_leaves_per_lobe'][lod]):
                count = crown['fine_leaves_per_lobe'][lod]
                z = 1-2*(k+.5)/count
                direction = np.array([math.sqrt(1-z*z)*math.cos(k*golden+j), math.sqrt(1-z*z)*math.sin(k*golden+j), z])
                template = templates[(j*7+k*11)%len(templates)]
                rotation = np.asarray(Vector((0, 0, 1)).rotation_difference(Vector(direction)).to_matrix())
                center = lobe['center'] + direction*lobe['radius']*.8
                A.append_face(data, template['xyz'] @ rotation.T*crown['fine_leaf_length_m']+center,
                              template['normals'] @ rotation.T, template['uv'], 2)
        xyz = np.asarray(data['vertices'])
        native = xyz * [100, -100, 100]
        assert np.all(native.min(0) >= allowed[0]-.001) and np.all(native.max(0) <= allowed[1]+.001), [native.min(0), native.max(0)]
        name = variant['name']+(f'_LOD{lod}' if lod else '')
        obj = A.make_mesh(name, data, materials)
        obj.hide_render = bool(lod)
        obj['island_feature'] = 'island_02'
        obj['source_prototype'] = variant['replaces']
        obj['lod'] = lod
        mesh = obj.data
        triangles = np.asarray([tuple(t.vertices) for t in mesh.loop_triangles])
        xyz = np.asarray([tuple(v.co) for v in mesh.vertices])
        double_area = np.linalg.norm(np.cross(xyz[triangles[:,1]]-xyz[triangles[:,0]], xyz[triangles[:,2]]-xyz[triangles[:,0]]),axis=1)
        normals = np.asarray([tuple(n.vector) for n in mesh.corner_normals])
        assert double_area.min() > 1e-12 and np.linalg.norm(normals, axis=1).min() > .99
        native = xyz*[100, -100, 100]
        rows.append(dict(name=name, replaces=variant['replaces'], lod=lod, triangles=len(triangles),
            triangles_per_material={str(i):sum(t.material_index==i for t in mesh.loop_triangles) for i in range(3)},
            lobes=len(canopy), cards=len(canopy)*crown['core_cards_per_lobe'][lod],
            fine_leaves=len(canopy)*crown['fine_leaves_per_lobe'][lod],
            bounds_unreal_cm=[native.min(0).tolist(), native.max(0).tolist()], allowed_bounds_cm=allowed.tolist(),
            zero_normals=0, zero_area_triangles=0, materials=[m.name for m in materials]))
        made.append(obj)
    for obj in list(bpy.data.objects):
        if obj not in made:
            bpy.data.objects.remove(obj, do_unlink=True)
    for image in bpy.data.images:
        if image.source == 'FILE':
            image.filepath = bpy.path.relpath(image.filepath, start=str(out))
    bpy.context.scene.unit_settings.system = 'METRIC'
    bpy.context.scene.unit_settings.scale_length = 1
    bpy.ops.wm.save_as_mainfile(filepath=str(dest), relative_remap=False)
    result = dict(result='ISLAND02_LEAF_CLUSTER_TREE_SAVED', blend_sha256=A.sha(dest), source_sha256=A.sha(source),
        guide_sha256=A.sha(guide_source), atlas_source_sha256=atlas_manifest['atlas_source_sha256'],
        author_sha256=A.sha(__file__), recipe_sha256=A.sha(A.CONFIG), lods=rows, runtime_rollout=False, AAA_accepted=False)
    (out/'tree-authoring-script.py').write_bytes(Path(__file__).read_bytes())
    (out/'manifest.json').write_text(json.dumps(result, indent=2)+'\n')
    bpy.ops.wm.open_mainfile(filepath=str(dest), use_scripts=False)
    return result
