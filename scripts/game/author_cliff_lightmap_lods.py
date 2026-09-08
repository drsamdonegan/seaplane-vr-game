"""Prepare all three authored lower-LOD lightmap channels through Blender MCP."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,importlib.util
ROOT=Path(__file__).resolve().parents[2]
SPEC=importlib.util.spec_from_file_location('_cliff_uv_shared',Path(__file__).with_name('author_cliff_lightmap_uv.py'))
V=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(V)
NAME=V.NAME
SEED=ROOT/'artifacts/environment/cliff-lightmap-uv-v4/CliffLightmapUV.blend'

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pack(o):
    bpy.ops.object.select_all(action='DESELECT');o.hide_set(False);o.select_set(True);bpy.context.view_layer.objects.active=o
    o.data.uv_layers.active_index=2
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.select_all(action='SELECT')
    result=bpy.ops.uv.pack_islands('EXEC_DEFAULT',rotate=True,rotate_method='ANY',scale=True,merge_overlap=False,
                                 margin_method='FRACTION',margin=8/2048,shape_method='CONCAVE')
    bpy.ops.object.mode_set(mode='OBJECT');assert result=={'FINISHED'}
    layer=o.data.uv_layers[2];uv=V.array(layer.data,'uv',2)*(1-4/2048)+2/2048;layer.data.foreach_set('uv',uv.ravel())
    o.data.uv_layers.active_index=0;o.data.uv_layers[0].active_render=True
    return uv

def main(repair=False):
    source=ROOT/'artifacts/environment/cliff-lightmap-lods-v1' if repair else None
    out=ROOT/('artifacts/environment/cliff-lightmap-lods-v2' if repair else 'artifacts/environment/cliff-lightmap-lods-v1')
    assert not out.exists(),'Retain previous source revision'
    bpy.ops.wm.open_mainfile(filepath=str(source/'CliffLightmapLODs.blend' if repair else SEED),use_scripts=False,load_ui=False)
    base=bpy.data.objects[NAME].data;base_before=V.snapshot(base);base_uv=V.array(base.uv_layers[2].data,'uv',2)
    out.mkdir(parents=True);rows=[]
    for lod,count in [(1,37725),(2,18861),(3,7545)]:
        name=NAME+'_LOD'+str(lod);o=bpy.data.objects[name];m=o.data
        assert len(m.polygons)==count and all(len(p.vertices)==3 for p in m.polygons) and not o.modifiers
        before=V.snapshot(m);faces=[]
        if repair:
            report=json.loads((ROOT/'gates/cliff-lightmap-lods'/name/'layout-verification.json').read_text())
            assert report['source_sha256']==sha(source/(name+'.npz'))
            faces=sorted({i for pair in report['layouts']['uv2']['all_overlap_pairs'] for i in pair})
            uv=V.array(m.uv_layers[2].data,'uv',2).reshape(-1,3,2)
            for index,face in enumerate(faces):uv[face]+=np.array((10+index*.1,10),dtype=np.float32)
            m.uv_layers[2].data.foreach_set('uv',uv.ravel())
        else:
            assert len(m.uv_layers)==2
            m.uv_layers.new(name='UV2LightmapPacked',do_init=False);m.uv_layers.active_index=2
            bpy.ops.object.select_all(action='DESELECT');o.hide_set(False);o.select_set(True);bpy.context.view_layer.objects.active=o
            bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.select_all(action='SELECT')
            assert bpy.ops.uv.smart_project(angle_limit=np.deg2rad(35),island_margin=8/2048,area_weight=0,correct_aspect=True,scale_to_bounds=False)=={'FINISHED'}
            bpy.ops.object.mode_set(mode='OBJECT')
        uv=pack(o) if not repair or faces else V.array(m.uv_layers[2].data,'uv',2)
        assert all(np.array_equal(before[k],v) for k,v in V.snapshot(m).items())
        np.savez_compressed(out/(name+'.npz'),**before,uv2=uv)
        rows.append(dict(name=name,lod=lod,triangles=count,isolated_overlap_faces=faces,metrics=V.metrics(m,uv),preserved_exact=list(before)))
    assert all(np.array_equal(base_before[k],v) for k,v in V.snapshot(base).items()) and np.array_equal(base_uv,V.array(base.uv_layers[2].data,'uv',2))
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'CliffLightmapLODs.blend'))
    report=dict(status='SOURCE_SAVED_REQUIRES_VERIFICATION',repair=repair,seed_sha256=sha(SEED),candidate_sha256=sha(out/'CliffLightmapLODs.blend'),lod0_preserved_exact=True,lods=rows,production_changed=False)
    (out/'manifest.json').write_text(json.dumps(report,indent=2)+'\n');return report

def export():
    out=ROOT/'artifacts/environment/cliff-lightmap-lods-v2';folder=out/'export';assert not folder.exists();folder.mkdir()
    allocation=json.loads((ROOT/'gates/cliff-lightmap-lods/allocation.json').read_text());rows=[]
    for lod in [1,2,3]:
        name=NAME+'_LOD'+str(lod);array_file=out/(name+'.npz');expected=np.load(array_file)
        evidence=ROOT/'gates/cliff-lightmap-lods/repaired'/name
        layout=json.loads((evidence/'layout-verification.json').read_text());padding=json.loads((evidence/'padding.json').read_text())
        assert layout['source_sha256']==padding['source_sha256']==sha(array_file)
        assert layout['layouts']['uv2']['overlapping_pairs']==0 and padding['status']=='PASS'
        bpy.ops.wm.open_mainfile(filepath=str(out/'CliffLightmapLODs.blend'),use_scripts=False,load_ui=False)
        o=bpy.data.objects[name];m=o.data
        assert all(np.array_equal(expected[k],v) for k,v in V.snapshot(m).items())
        assert np.array_equal(expected['uv2'],V.array(m.uv_layers[2].data,'uv',2))
        bpy.ops.object.select_all(action='DESELECT');o.hide_set(False);o.select_set(True);bpy.context.view_layer.objects.active=o
        m.vertices.foreach_set('co',(expected['vertices']*np.float32(100)).ravel());m.update()
        bpy.context.scene.unit_settings.scale_length=.01
        file=folder/(name+'.fbx')
        bpy.ops.export_scene.fbx(filepath=str(file),use_selection=True,object_types={'MESH'},global_scale=1,
            apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',use_mesh_modifiers=False,mesh_smooth_type='FACE',
            use_tspace=True,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,
            bake_space_transform=False,path_mode='STRIP',embed_textures=False)
        rows.append(dict(lod=lod,name=name,fbx_sha256=sha(file),arrays_sha256=sha(array_file)))
    bpy.ops.wm.open_mainfile(filepath=str(out/'CliffLightmapLODs.blend'),use_scripts=False,load_ui=False)
    assert not bpy.data.is_dirty
    report=dict(status='FRESH_SOURCE_EXPORT_PASS',lods=rows,lod0_preserved=True,allocation=allocation,native_verified=False,dirty=False)
    (out/'export.json').write_text(json.dumps(report,indent=2)+'\n');return report
