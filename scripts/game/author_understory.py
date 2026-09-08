"""Copy eight inspected plant variants and source LODs without changing their geometry."""
from pathlib import Path
import hashlib, json
import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    profile = ROOT / 'scripts/game/understory.json'
    p = json.loads(profile.read_text())
    assert p['stage'] == 'SOURCE_INSPECTED' and p['source_cycles_used'] < 3
    out = ROOT / p['source_directory']
    assert not out.exists(), 'Preserve prior candidate'
    out.mkdir(parents=True)
    inspection = json.loads((ROOT / 'gates/understory-source/inspection.json').read_text())
    bpy.ops.wm.read_homefile(use_empty=True, use_factory_startup=True)
    scene = bpy.context.scene
    rows, made, sources = [], [], {}
    for asset, settings in p['plants'].items():
        upstream = ROOT / 'artifacts/environment/understory-source' / asset
        source = upstream / (asset + '_2k.blend')
        sources[asset] = sha(source)
        assert sources[asset] == inspection[asset]['source_sha256']
        provenance = json.loads((upstream / 'provenance.json').read_text())
        for name, r in provenance['files'].items():
            assert sha(upstream / name) == r['sha256']
        with bpy.data.libraries.load(str(source), link=False) as (a, b):
            b.objects = [o['name'] for o in inspection[asset]['objects'] if o['type'] == 'MESH']
        imported = {o.name: o for o in b.objects}
        for variant in 'abcd':
            lods = []
            for lod in range(settings['source_lods']):
                src_name = asset + '_' + variant + ('_LOD' + str(lod) if asset == 'shrub_04' else '')
                src = imported[src_name]
                assert not src.modifiers and not src.parent and tuple(src.scale) == (1, 1, 1)
                name = 'SM_Understory_' + settings['role'] + '_' + variant.upper() + ('_LOD' + str(lod) if lod else '')
                mesh = src.data.copy()
                mesh.name = name
                obj = bpy.data.objects.new(name, mesh)
                scene.collection.objects.link(obj)
                obj.hide_render = lod != 0
                made.append(obj)
                mesh.calc_loop_triangles()
                src.data.calc_loop_triangles()
                xyz = np.array([tuple(v.co) for v in mesh.vertices])
                uv = np.array([tuple(v.uv) for v in mesh.uv_layers.active.data])
                normals = np.array([tuple(n.vector) for n in mesh.corner_normals])
                assert np.array_equal(xyz, np.array([tuple(v.co) for v in src.data.vertices]))
                assert np.array_equal(uv, np.array([tuple(v.uv) for v in src.data.uv_layers.active.data]))
                assert np.array_equal(normals, np.array([tuple(n.vector) for n in src.data.corner_normals]))
                cm = xyz * [100, -100, 100]
                lods.append(dict(name=name, lod=lod, triangles=len(mesh.loop_triangles), vertices=len(mesh.vertices),
                    source_object=src_name, positions_uv_normals_exact=True,
                    bounds_unreal_cm=[cm.min(0).tolist(), cm.max(0).tolist()]))
            rows.append(dict(asset=asset, variant=variant, lods=lods))
        for obj in imported.values():
            bpy.data.objects.remove(obj, do_unlink=True)
        for img in bpy.data.images:
            if img.name.startswith(asset):
                target = upstream / 'textures' / Path(img.filepath.replace('\\', '/')).name
                assert target.is_file(), target
                img.filepath = str(target)
                img.reload()
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.scale_length = 1
    bpy.ops.wm.save_as_mainfile(filepath=str(out / 'Understory.blend'))
    for obj in made:
        bpy.ops.object.select_all(action='DESELECT')
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        # Export a temporary mesh copy to avoid quantizing the saved source vertices.
        original = obj.data
        obj.data = original.copy()
        for v in obj.data.vertices:
            v.co *= 100
        scene.unit_settings.scale_length = .01
        bpy.ops.export_scene.fbx(filepath=str(out / (obj.name + '.fbx')), use_selection=True, object_types={'MESH'},
            global_scale=1, apply_unit_scale=True, apply_scale_options='FBX_SCALE_UNITS', use_mesh_modifiers=False,
            mesh_smooth_type='FACE', use_tspace=True, add_leaf_bones=False, bake_anim=False, axis_forward='X', axis_up='Z',
            use_space_transform=False, bake_space_transform=False, path_mode='STRIP', embed_textures=False)
        temp = obj.data
        obj.data = original
        bpy.data.meshes.remove(temp)
    bpy.ops.wm.open_mainfile(filepath=str(out / 'Understory.blend'), use_scripts=False, load_ui=False)
    for row in rows:
        for lod in row['lods']:
            mesh = bpy.data.objects[lod['name']].data
            mesh.calc_loop_triangles()
            assert len(mesh.loop_triangles) == lod['triangles']
    assert not bpy.data.is_dirty
    result = dict(result='UNDERSTORY_SOURCE_SAVED', sources=sources, variants=rows,
                  files={f.name:sha(f) for f in out.iterdir() if f.is_file()}, source_clean=True, AAA_accepted=False)
    (out / 'manifest.json').write_text(json.dumps(result, indent=2) + '\n')
    p.update(stage='SOURCE_PREPARED', source_cycles_used=p['source_cycles_used'] + 1)
    profile.write_text(json.dumps(p, indent=2) + '\n')
    return result
