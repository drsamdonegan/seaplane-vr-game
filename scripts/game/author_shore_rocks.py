"""Create source-UV coastal rock derivatives through Blender MCP."""
from pathlib import Path
import hashlib
import json
import bpy
import bmesh
import numpy as np

ROOT = Path(__file__).resolve().parents[2]


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    profile = json.loads((ROOT / 'scripts/game/environment_shore_rocks.json').read_text())
    out = ROOT / profile['source_directory']
    assert not out.exists(), 'Preserve earlier authoring candidate'
    out.mkdir(parents=True)
    rows = []
    for asset in profile['assets']:
        src = ROOT / 'artifacts/environment/polyhaven-source' / asset['source']
        source = src / (asset['source'] + '_4k.blend')
        pinned = json.loads((src / 'provenance.json').read_text())['files']
        for name, record in pinned.items():
            assert sha(src / name) == record['sha256']
        bpy.ops.wm.open_mainfile(filepath=str(source), use_scripts=False, load_ui=False)
        original = bpy.data.objects[asset['object']]
        # Preserve the publisher's evaluated custom normals before further simplification.
        base = bpy.data.meshes.new_from_object(original.evaluated_get(bpy.context.evaluated_depsgraph_get()), preserve_all_data_layers=True, depsgraph=bpy.context.evaluated_depsgraph_get())
        made, lods = [], []
        for lod, ratio in enumerate(asset['ratios']):
            name = asset['name'] + ('_LOD' + str(lod) if lod else '')
            mesh = base.copy()
            obj = bpy.data.objects.new(name, mesh)
            bpy.context.scene.collection.objects.link(obj)
            bpy.ops.object.select_all(action='DESELECT')
            obj.select_set(True)
            bpy.context.view_layer.objects.active = obj
            if ratio < 1:
                mod = obj.modifiers.new('Distance detail reduction', 'DECIMATE')
                mod.ratio = ratio
                mod.use_collapse_triangulate = True
                bpy.ops.object.modifier_apply(modifier=mod.name)
            mesh = obj.data
            mesh.name = name
            assert list(mesh.uv_layers.keys()) == ['UVMap']
            assert len(mesh.materials) == 1 and mesh.materials[0].name == asset['source']
            mesh.calc_loop_triangles()
            xyz = np.array([tuple(v.co) for v in mesh.vertices])
            bm = bmesh.new()
            bm.from_mesh(mesh)
            edges = [e for e in bm.edges if e.is_boundary]
            boundary_z = [v.co.z for e in edges for v in e.verts]
            bm.free()
            uv = np.array([tuple(v.uv) for v in mesh.uv_layers.active.data])
            triangles = np.array([tuple(t.vertices) for t in mesh.loop_triangles])
            areas = np.linalg.norm(np.cross(xyz[triangles[:, 1]]-xyz[triangles[:, 0]], xyz[triangles[:, 2]]-xyz[triangles[:, 0]]), axis=1)/2
            assert np.isfinite(xyz).all() and np.isfinite(uv).all() and areas.min() > 1e-12
            cm = xyz * [100, -100, 100]
            lods.append({'lod': lod, 'name': name, 'triangles': len(triangles), 'vertices': len(xyz),
                         'bounds_unreal_cm': [cm.min(0).tolist(), cm.max(0).tolist()],
                         'boundary_edges': len(edges), 'boundary_z_m': [min(boundary_z), max(boundary_z)] if boundary_z else None,
                         'uv_range': [uv.min(0).tolist(), uv.max(0).tolist()], 'minimum_triangle_area_m2': float(areas.min())})
            made.append(obj)
        for obj in list(bpy.data.objects):
            if obj not in made:
                bpy.data.objects.remove(obj, do_unlink=True)
        for img in bpy.data.images:
            path = src / 'textures' / Path(img.filepath.replace('\\', '/')).name
            if path.is_file():
                img.filepath = str(path)
                img.reload()
        bpy.context.scene.unit_settings.system = 'METRIC'
        bpy.context.scene.unit_settings.scale_length = 1
        for obj in made:
            obj.hide_render = obj != made[0]
        bpy.ops.wm.save_as_mainfile(filepath=str(out / (asset['name'] + '.blend')))
        for obj, row in zip(made, lods):
            bpy.ops.object.select_all(action='DESELECT')
            obj.select_set(True)
            bpy.context.view_layer.objects.active = obj
            for v in obj.data.vertices:
                v.co *= 100
            bpy.context.scene.unit_settings.scale_length = .01
            bpy.ops.export_scene.fbx(filepath=str(out / (row['name'] + '.fbx')), use_selection=True,
                object_types={'MESH'}, global_scale=1, apply_unit_scale=True, apply_scale_options='FBX_SCALE_UNITS',
                use_mesh_modifiers=False, mesh_smooth_type='FACE', use_tspace=True, add_leaf_bones=False,
                bake_anim=False, axis_forward='X', axis_up='Z', use_space_transform=False,
                bake_space_transform=False, path_mode='STRIP', embed_textures=False)
            for v in obj.data.vertices:
                v.co *= .01
        rows.append({'name': asset['name'], 'source': asset['source'], 'source_sha256': sha(source), 'lods': lods})
        assert sha(source) == pinned[source.name]['sha256']
    result = {'result': 'BLENDER_SHORE_ROCKS_SAVED', 'assets': rows,
              'files': {f.name: sha(f) for f in out.iterdir() if f.is_file()}, 'AAA_accepted': False}
    (out / 'manifest.json').write_text(json.dumps(result, indent=2) + '\n')
    bpy.ops.wm.open_mainfile(filepath=str(out / (profile['assets'][-1]['name'] + '.blend')), use_scripts=False, load_ui=False)
    return result
