"""Explicit triangle transport for the existing saved plant geometry and attributes."""
from pathlib import Path
import hashlib, json
import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[2]


def main():
    p = json.loads((ROOT / 'scripts/game/understory.json').read_text())
    source_dir = ROOT / p['source_directory']
    source = source_dir / 'Understory.blend'
    manifest = json.loads((source_dir / 'manifest.json').read_text())
    assert hashlib.sha256(source.read_bytes()).hexdigest() == manifest['files']['Understory.blend']
    out = source_dir / 'triangulated'
    assert not out.exists()
    out.mkdir()
    bpy.ops.wm.open_mainfile(filepath=str(source), use_scripts=False, load_ui=False)
    rows = []
    for variant in manifest['variants']:
        for lod in variant['lods']:
            obj = bpy.data.objects[lod['name']]
            original = obj.data
            original.calc_loop_triangles()
            xyz = np.array([tuple(v.co) for v in original.vertices])
            triangles = np.array([tuple(t.vertices) for t in original.loop_triangles])
            loops = np.array([tuple(t.loops) for t in original.loop_triangles])
            uv = np.array([tuple(v.uv) for v in original.uv_layers.active.data])[loops].reshape(-1, 2)
            normals = np.array([tuple(n.vector) for n in original.corner_normals])[loops].reshape(-1, 3)
            mesh = bpy.data.meshes.new('Explicit triangle export')
            mesh.from_pydata((xyz * 100).tolist(), [], triangles.tolist())
            mesh.update()
            mesh.materials.append(original.materials[0])
            layer = mesh.uv_layers.new(name='UVMap')
            for dest, src in zip(layer.data, uv):
                dest.uv = src
            for poly in mesh.polygons:
                poly.use_smooth = True
            mesh.normals_split_custom_set(normals.tolist())
            error = float(np.max(np.abs(np.array([tuple(n.vector) for n in mesh.corner_normals]) - normals)))
            assert error < .004 and np.array_equal(np.array([tuple(v.uv) for v in layer.data]), uv)
            obj.data = mesh
            bpy.ops.object.select_all(action='DESELECT')
            obj.select_set(True)
            bpy.context.view_layer.objects.active = obj
            bpy.context.scene.unit_settings.scale_length = .01
            bpy.ops.export_scene.fbx(filepath=str(out / (obj.name + '.fbx')), use_selection=True, object_types={'MESH'},
                global_scale=1, apply_unit_scale=True, apply_scale_options='FBX_SCALE_UNITS', use_mesh_modifiers=False,
                mesh_smooth_type='FACE', use_tspace=True, add_leaf_bones=False, bake_anim=False, axis_forward='X', axis_up='Z',
                use_space_transform=False, bake_space_transform=False, path_mode='STRIP', embed_textures=False)
            rows.append(dict(name=obj.name, triangles=len(triangles), source_loop_uv_exact=True, corner_normal_max_error=error))
            obj.data = original
            bpy.data.meshes.remove(mesh)
    bpy.ops.wm.open_mainfile(filepath=str(source), use_scripts=False, load_ui=False)
    assert not bpy.data.is_dirty and hashlib.sha256(source.read_bytes()).hexdigest() == manifest['files']['Understory.blend']
    result = dict(result='EXPLICIT_TRIANGLE_EXPORT_PASS', rows=rows, variants=manifest['variants'],
                  files={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in out.iterdir()}, source_unchanged=True)
    (out / 'manifest.json').write_text(json.dumps(result, indent=2) + '\n')
    p.update(export_directory=str(out.relative_to(ROOT)).replace('\\', '/'), stage='SOURCE_REVIEWED',
             source_verdict='Four varied shrubs and four ferns have intact silhouettes in front/overhead source views; native review pending.')
    (ROOT / 'scripts/game/understory.json').write_text(json.dumps(p, indent=2) + '\n')
    return result
