"""Blender MCP-only UV derivative of the accepted runtime beach source."""
from pathlib import Path
import bpy
import hashlib
import importlib.util
import json
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT/'artifacts/navigation/island-nav-900x30-runtime-v1/Island_Navigable_Runtime.blend'
OUT = ROOT/'artifacts/environment/beach-lightmap-uv-v1'


def main():
    assert not OUT.exists(), 'Retain previous source'
    spec = importlib.util.spec_from_file_location('_beach_uv_shared', ROOT/'scripts/game/author_cliff_lightmap_uv.py')
    v = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(v)
    bpy.ops.wm.open_mainfile(filepath=str(SOURCE), use_scripts=False, load_ui=False)
    source_sha = hashlib.sha256(SOURCE.read_bytes()).hexdigest()
    OUT.mkdir(parents=True)
    rows = []
    for lod, count in enumerate([47441, 23719, 11859, 4743]):
        name = 'SM_NAV_Beach' + ('_LOD'+str(lod) if lod else '')
        o = bpy.data.objects[name]
        m = o.data
        assert len(m.polygons) == count and all(len(p.vertices)==3 for p in m.polygons)
        assert len(m.uv_layers)==2 and not o.modifiers and tuple(o.scale)==(1,1,1)
        before = v.snapshot(m)
        matrix = [list(x) for x in o.matrix_world]
        resolution = 2048//2**lod
        m.uv_layers.new(name='UV2BeachLightmap', do_init=False)
        m.uv_layers.active_index=2
        bpy.ops.object.select_all(action='DESELECT')
        o.hide_set(False)
        o.select_set(True)
        bpy.context.view_layer.objects.active=o
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.select_all(action='SELECT')
        assert bpy.ops.uv.smart_project(angle_limit=np.deg2rad(35), island_margin=8/resolution,
                                        area_weight=0, correct_aspect=True, scale_to_bounds=False)=={'FINISHED'}
        assert bpy.ops.uv.pack_islands('EXEC_DEFAULT',rotate=True,rotate_method='ANY',scale=True,
                                      merge_overlap=False,margin_method='FRACTION',margin=8/resolution,
                                      shape_method='CONCAVE')=={'FINISHED'}
        bpy.ops.object.mode_set(mode='OBJECT')
        # Reacquire RNA after mode change; stale UV references can corrupt data.
        uv=v.array(m.uv_layers[2].data,'uv',2)*(1-8/resolution)+4/resolution
        m.uv_layers[2].data.foreach_set('uv',uv.ravel())
        m.uv_layers.active_index=0
        m.uv_layers[0].active_render=True
        assert all(np.array_equal(before[k],x) for k,x in v.snapshot(m).items())
        assert matrix==[list(x) for x in o.matrix_world]
        np.savez_compressed(OUT/(name+'.npz'), **before, uv2=uv)
        rows.append(dict(name=name,lod=lod,triangles=count,provisional_effective_resolution=resolution,
                         preserved_exact=list(before),metrics=v.metrics(m,uv)))
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'BeachLightmapUV.blend'))
    assert hashlib.sha256(SOURCE.read_bytes()).hexdigest()==source_sha
    report=dict(status='SOURCE_SAVED_REQUIRES_FULL_VERIFICATION',source_sha256=source_sha,
                source=str(SOURCE.relative_to(ROOT)),candidate_sha256=hashlib.sha256((OUT/'BeachLightmapUV.blend').read_bytes()).hexdigest(),
                production_changed=False,base_resolution_provisional=2048,lods=rows)
    (OUT/'manifest.json').write_text(json.dumps(report,indent=2)+'\n')
    return report


def export():
    folder=OUT/'export'
    assert not folder.exists()
    folder.mkdir()
    spec=importlib.util.spec_from_file_location('_beach_uv_export_shared',ROOT/'scripts/game/author_cliff_lightmap_uv.py')
    v=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(v)
    rows=[]
    for lod in range(4):
        name='SM_NAV_Beach'+('_LOD'+str(lod) if lod else '')
        array_file=OUT/(name+'.npz')
        expected=np.load(array_file)
        evidence=ROOT/'gates/beach-lightmap'/('lod'+str(lod))
        layout=json.loads((evidence/'layout-verification.json').read_text())
        padding=json.loads((evidence/'padding.json').read_text())
        assert layout['source_sha256']==padding['source_sha256']==hashlib.sha256(array_file.read_bytes()).hexdigest()
        assert layout['layouts']['uv2']['overlapping_pairs']==0 and padding['status']=='PASS'
        bpy.ops.wm.open_mainfile(filepath=str(OUT/'BeachLightmapUV.blend'),use_scripts=False,load_ui=False)
        o=bpy.data.objects[name]
        m=o.data
        assert all(np.array_equal(expected[k],x) for k,x in v.snapshot(m).items())
        assert np.array_equal(expected['uv2'],v.array(m.uv_layers[2].data,'uv',2))
        bpy.ops.object.select_all(action='DESELECT')
        o.hide_set(False)
        o.select_set(True)
        bpy.context.view_layer.objects.active=o
        m.vertices.foreach_set('co',(expected['vertices']*np.float32(100)).ravel())
        m.update()
        bpy.context.scene.unit_settings.scale_length=.01
        file=folder/(name+'.fbx')
        assert bpy.ops.export_scene.fbx(filepath=str(file),use_selection=True,object_types={'MESH'},global_scale=1,
            apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',use_mesh_modifiers=False,mesh_smooth_type='FACE',
            use_tspace=True,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,
            bake_space_transform=False,path_mode='STRIP',embed_textures=False)=={'FINISHED'}
        rows.append(dict(lod=lod,name=name,fbx_sha256=hashlib.sha256(file.read_bytes()).hexdigest()))
    bpy.ops.wm.open_mainfile(filepath=str(OUT/'BeachLightmapUV.blend'),use_scripts=False,load_ui=False)
    assert not bpy.data.is_dirty
    report=dict(status='FRESH_SOURCE_EXPORT_PASS',lods=rows,dirty=False,native_verified=False)
    (OUT/'export.json').write_text(json.dumps(report,indent=2)+'\n')
    return report
