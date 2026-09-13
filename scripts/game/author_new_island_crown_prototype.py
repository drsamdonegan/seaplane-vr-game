"""Fit the fuller licensed crown without thinning leaves or discarding custom normals."""
from pathlib import Path
import hashlib
import json
import math

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / 'scripts/game/new_island_crown_prototype_v1.json'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def points(mesh):
    values = np.empty(len(mesh.vertices)*3, dtype=np.float32)
    mesh.vertices.foreach_get('co', values)
    return values.reshape(-1, 3).astype(np.float64)


def main():
    cfg = json.loads(CONFIG.read_text())
    source = ROOT / cfg['source_blend']
    out = ROOT / cfg['source_directory']
    assert Path(bpy.data.filepath).resolve() == source.resolve() and not bpy.data.is_dirty
    assert sha(source) == cfg['source_sha256'] and not out.exists()
    placement = json.loads((ROOT / cfg['placement_recipe']).read_text())
    variant = cfg['variants'][0]
    old = next(p for p in placement['prototypes'] if p['name'] == variant['replaces'])
    bounds = np.asarray(old['bounds_cm'], dtype=np.float64)
    target = bounds * [0.01, -0.01, 0.01]
    lower, upper = target.min(0), target.max(0)
    sources = [bpy.data.objects[cfg['source_object'] + (f'_LOD{i}' if i else '')] for i in range(4)]
    for obj in sources:
        attribute = obj.data.attributes.get('custom_normal')
        assert attribute and attribute.data_type == 'FLOAT_VECTOR' and attribute.domain == 'CORNER'
    xyz = [points(o.data) for o in sources]
    aggregate = np.concatenate(xyz)
    choices = []
    for degrees in range(0, 360, cfg['fit_yaw_step_deg']):
        angle = math.radians(degrees)
        rotation = np.array([[math.cos(angle), -math.sin(angle), 0],
                             [math.sin(angle), math.cos(angle), 0], [0, 0, 1]])
        rotated = aggregate @ rotation.T
        lo, hi = rotated.min(0), rotated.max(0)
        xy_scale = min(*(lower[:2]/lo[:2]), *(upper[:2]/hi[:2])) * cfg['bounds_margin']
        choices.append((xy_scale, degrees, rotation))
    xy_scale, degrees, rotation = max(choices, key=lambda c: (c[0], -c[1]))
    z_scale = upper[2]/aggregate[:, 2].max() * cfg['bounds_margin']
    below_scale = lower[2]/aggregate[:, 2].min() * cfg['bounds_margin']
    transform = np.diag([xy_scale, xy_scale, z_scale]) @ rotation
    below_transform = np.diag([xy_scale, xy_scale, below_scale]) @ rotation
    normal_transform = np.linalg.inv(transform).T
    below_normal_transform = np.linalg.inv(below_transform).T
    out.mkdir(parents=True)
    (out / 'authoring-config.json').write_bytes(CONFIG.read_bytes())
    (out / 'authoring-script.py').write_bytes(Path(__file__).read_bytes())
    for image in bpy.data.images:
        if image.source == 'FILE':
            image.filepath = str(Path(bpy.path.abspath(image.filepath)).resolve())
            assert Path(image.filepath).is_file()
    made, rows = [], []
    for lod, (original, original_points) in enumerate(zip(sources, xyz)):
        original.data.calc_loop_triangles()
        original_normals = np.asarray([tuple(n.vector) for n in original.data.corner_normals])
        assert np.linalg.norm(original_normals, axis=1).min() > 0.99
        name = variant['name'] + (f'_LOD{lod}' if lod else '')
        mesh = original.data.copy()
        mesh.name = name
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.scene.collection.objects.link(obj)
        transformed = original_points @ transform.T
        below = original_points[:, 2] < 0
        transformed[below] = original_points[below] @ below_transform.T
        mesh.vertices.foreach_set('co', transformed.astype(np.float32).ravel())
        desired_normals = original_normals @ normal_transform.T
        loop_vertices = np.asarray([loop.vertex_index for loop in mesh.loops])
        below_loops = below[loop_vertices]
        desired_normals[below_loops] = original_normals[below_loops] @ below_normal_transform.T
        desired_normals /= np.linalg.norm(desired_normals, axis=1)[:, None]
        mesh.attributes['custom_normal'].data.foreach_set('vector', desired_normals.astype(np.float32).ravel())
        mesh.update()
        mesh.calc_loop_triangles()
        actual_points = points(mesh)
        actual_normals = np.asarray([tuple(n.vector) for n in mesh.corner_normals])
        assert np.linalg.norm(actual_normals, axis=1).min() > 0.99
        angular_error = float(np.degrees(np.arccos(np.clip(np.sum(actual_normals*desired_normals, axis=1), -1, 1))).max())
        assert angular_error < 0.1, angular_error
        triangles = np.asarray([tuple(t.vertices) for t in mesh.loop_triangles])
        cross = np.cross(actual_points[triangles[:, 1]]-actual_points[triangles[:, 0]],
                         actual_points[triangles[:, 2]]-actual_points[triangles[:, 0]])
        assert np.linalg.norm(cross, axis=1).min() > 1e-12
        native = actual_points * [100, -100, 100]
        assert np.all(native.min(0) >= bounds[0]-0.001) and np.all(native.max(0) <= bounds[1]+0.001)
        assert len(mesh.uv_layers) == 1 and len(mesh.loop_triangles) == len(original.data.loop_triangles)
        assert all(tuple(a.uv) == tuple(b.uv) for a, b in zip(mesh.uv_layers.active.data, original.data.uv_layers.active.data))
        obj.hide_render = bool(lod)
        obj['island_feature'] = 'island_02'
        obj['source_prototype'] = variant['replaces']
        obj['lod'] = lod
        made.append(obj)
        rows.append(dict(name=name, replaces=variant['replaces'], lod=lod, triangles=len(triangles),
                         vertices=len(mesh.vertices), custom_normals=True, zero_normals=0, zero_area_triangles=0,
                         normal_fit_error_deg=angular_error, bounds_unreal_cm=[native.min(0).tolist(), native.max(0).tolist()],
                         allowed_bounds_cm=bounds.tolist(), materials=[m.name for m in mesh.materials]))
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
    result = dict(result='ISLAND02_DENSE_CROWN_SOURCE_SAVED', blend_sha256=sha(dest), source_sha256=sha(source),
                  recipe_sha256=sha(CONFIG), author_sha256=sha(__file__), lods=rows,
                  fit=dict(yaw_deg=degrees, xy_scale=xy_scale, z_scale=z_scale, below_ground_z_scale=below_scale),
                  runtime_rollout=False, AAA_accepted=False)
    (out / 'manifest.json').write_text(json.dumps(result, indent=2) + '\n')
    assert sha(source) == cfg['source_sha256']
    bpy.ops.wm.open_mainfile(filepath=str(dest), use_scripts=False)
    return result
