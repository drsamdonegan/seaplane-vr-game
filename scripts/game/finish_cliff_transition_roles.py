"""Blender MCP: isolate transition faces for world-projected native limestone."""
from pathlib import Path
import hashlib
import importlib.util
import json
import os
import shutil

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[2]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p = json.loads((ROOT / 'scripts/game/environment_cliff_transition.json').read_text(encoding='utf-8'))
    assert p['status'] == 'SOURCE_PREPARATION_FOR_FINAL_EF3_CYCLE', 'Parked source experiment; do not repeat'
    source = ROOT / p['source_geometry_directory']
    source_blend = source / 'CliffTransition.blend'
    m = json.loads((source / 'manifest.json').read_text(encoding='utf-8'))
    assert sha(source_blend) == m['files'][source_blend.name]
    assert Path(bpy.data.filepath) == source_blend and not bpy.data.is_dirty
    out = ROOT / p['source_directory']
    assert not out.exists()
    spec = importlib.util.spec_from_file_location('_transition_arrays', ROOT / 'scripts/game/author_cliff_transition.py')
    A = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(A)
    role = bpy.data.materials.new('Transition_Limestone')
    role.use_nodes = True
    role.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.52, .48, .40, 1)
    role.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = p['transition_material']['roughness']
    rows = []
    for row in m['rows']:
        obj = bpy.data.objects[row['name']]
        mesh = obj.data
        xyz, faces, uv, normals = A.arrays(mesh)
        original_loops = row['original_triangles'] * 3
        assert len(mesh.materials) == 1
        mesh.materials.append(role)
        new_uv = uv.copy()
        tile_m = p['transition_material']['tile_size_cm'] / 100
        for poly in mesh.polygons[row['original_triangles']:]:
            poly.material_index = 1
            co = xyz[list(poly.vertices)].astype(float)
            n = np.cross(co[1] - co[0], co[2] - co[0])
            keep = [axis for axis in range(3) if axis != int(np.argmax(np.abs(n)))]
            # Stable fallback tangent coordinates; the native material uses world projection.
            new_uv[list(poly.loop_indices)] = co[:, keep] / tile_m
        mesh.uv_layers.active.data.foreach_set('uv', new_uv.ravel())
        mesh.update()
        read_xyz, read_faces, read_uv, read_normals = A.arrays(mesh)
        assert np.array_equal(read_xyz, xyz) and np.array_equal(read_faces, faces) and np.array_equal(read_normals, normals)
        assert np.array_equal(read_uv[:original_loops], uv[:original_loops])
        assert all(poly.material_index == 0 for poly in mesh.polygons[:row['original_triangles']])
        assert all(poly.material_index == 1 for poly in mesh.polygons[row['original_triangles']:])
        rows.append({**row, 'uvs_sha256': A.digest(read_uv), 'material_roles': {'mountainside': row['original_triangles'], 'Transition_Limestone': row['added_triangles']}, 'transition_uv_usage': 'Fallback tangents only; native world projection supplies texture coordinates'})
    out.mkdir(parents=True)
    bpy.context.scene.unit_settings.scale_length = 1
    blend = out / 'CliffTransition.blend'
    assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(blend))
    for row in rows:
        obj = bpy.data.objects[row['name']]
        xyz, faces, uv, normals = A.arrays(obj.data)
        shutil.copyfile(source / (row['name'] + '.npz'), out / (row['name'] + '.npz'))
        bpy.ops.object.select_all(action='DESELECT')
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        obj.data.vertices.foreach_set('co', (xyz * 100).ravel())
        obj.data.update()
        bpy.context.scene.unit_settings.scale_length = .01
        assert 'FINISHED' in bpy.ops.export_scene.fbx(filepath=str(out / (obj.name + '.fbx')), use_selection=True, object_types={'MESH'}, global_scale=1, apply_unit_scale=True, apply_scale_options='FBX_SCALE_UNITS', use_mesh_modifiers=False, mesh_smooth_type='FACE', use_tspace=True, add_leaf_bones=False, bake_anim=False, axis_forward='X', axis_up='Z', use_space_transform=False, bake_space_transform=False, path_mode='STRIP', embed_textures=False)
        obj.data.vertices.foreach_set('co', xyz.ravel())
        obj.data.update()
    bpy.ops.wm.open_mainfile(filepath=str(blend), use_scripts=False, load_ui=False)
    for row in rows:
        mesh = bpy.data.objects[row['name']].data
        xyz, faces, uv, normals = A.arrays(mesh)
        for key, value in [('vertices', xyz), ('triangles', faces), ('uvs', uv), ('normals', normals)]:
            assert A.digest(value) == row[key + '_sha256']
        assert [mat.name for mat in mesh.materials] == ['mountainside', 'Transition_Limestone']
        assert sum(poly.material_index == 1 for poly in mesh.polygons) == row['added_triangles']
    assert not bpy.data.is_dirty and sha(source_blend) == m['files'][source_blend.name]
    report = {'result': 'CLIFF_TRANSITION_ROLES_SAVED', 'pid': os.getpid(), 'parameters': p, 'rows': rows, 'files': {f.name: sha(f) for f in out.iterdir() if f.is_file()}, 'native_imported': False, 'visually_reviewed': False, 'source_geometry_preserved': True, 'native_material_pending': True}
    (out / 'manifest.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    return report
