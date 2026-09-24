"""Persist float corner normals as a new source; geometry, UVs, roles and plants remain exact."""
from pathlib import Path
import bpy,numpy as np,json,runpy,hashlib,math,time,traceback,os
H=Path(__file__).parent;P=H.with_name('cliff-cage-v069');S=P/'DriftwoodCove_AngularStudy.blend';T=H/'DriftwoodCove_AngularStudy.blend'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def run():
    assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==S.resolve();assert not T.exists()
    assert json.loads((H/'normal-storage-control.json').read_text())['result']=='FLOAT_NORMAL_STORAGE_CONTROL_PASS'
    G=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'));arr=G['array'];sig=G['signature'];snap=runpy.run_path(str(H.with_name('cliff-cage-v067')/'save-study.py'))['plant_snapshot']
    parent=json.loads((P/'source-manifest.json').read_text());assert sha(S)==parent['source_sha256'];before=json.loads((P/'source-readback.json').read_text());assert snap(sig)==before['plant_signatures']
    m=bpy.data.objects['SM_Island02_Continuous69'].data;v=arr(m.vertices,'co',3,np.float32);f=arr(m.loops,'vertex_index',1,np.int32).reshape(-1,3);uv=arr(m.uv_layers.active.data,'uv',2,np.float32);roles=arr(m.polygons,'material_index',1,np.int32);slots=[x.name for x in m.materials];start=time.monotonic();r=dict(pid=os.getpid(),source_saved=False,native_accepted=False,production_promoted=False)
    try:
        path=H.with_name('cliff-cage-v064')/'scan-beds-study.py';lib=runpy.run_path(str(path));code=path.read_text();a=code.index('def proto_normals');b=code.index('\ndef envelope',a);scope=dict(np=np,math=math,unit=lib['unit']);exec(code[a:b].replace('math.radians(14)','math.radians(8)'),scope);wanted=scope['proto_normals'](v,f)
        m.attributes.remove(m.attributes['custom_normal']);m.attributes.new('custom_normal','FLOAT_VECTOR','CORNER').data.foreach_set('vector',wanted.ravel());m.update()
        expected=json.loads(json.dumps(sig(bpy.data.objects['SM_Island02_Continuous69'])));bpy.ops.wm.save_as_mainfile(filepath=str(T),compress=True);r['source_saved']=True;bpy.ops.wm.open_mainfile(filepath=str(T),use_scripts=False,load_ui=False)
        m=bpy.data.objects['SM_Island02_Continuous69'].data;assert not bpy.data.is_dirty and len(bpy.data.objects)==823 and m.attributes['custom_normal'].data_type=='FLOAT_VECTOR'
        assert json.loads(json.dumps(sig(bpy.data.objects['SM_Island02_Continuous69'])))==expected and snap(sig)==before['plant_signatures']
        assert np.array_equal(arr(m.vertices,'co',3,np.float32),v) and np.array_equal(arr(m.loops,'vertex_index',1,np.int32).reshape(-1,3),f) and np.array_equal(arr(m.uv_layers.active.data,'uv',2,np.float32),uv) and np.array_equal(arr(m.polygons,'material_index',1,np.int32),roles) and [x.name for x in m.materials]==slots
        actual=arr(m.corner_normals,'vector',3,np.float32).reshape(-1,3,3);assert np.max(abs(actual-wanted))<1e-6
        (H/'source-readback.json').write_text(json.dumps(dict(terrain_signature=expected,plant_signatures=before['plant_signatures']),indent=2)+'\n')
        r.update(result='SOURCE70_FLOAT_NORMALS_SAVED_REOPENED',source=str(T),source_sha256=sha(T),source_bytes=T.stat().st_size,parent69_sha256=parent['source_sha256'],terrain_triangles=len(f),terrain_vertices=len(v),all822_plants_exact=True,geometry_uv_roles_exact=True,normal_attribute_type='FLOAT_VECTOR',normal_max_component_error=float(np.max(abs(actual-wanted))),source_save_reopen_exact=True,known_root_defects=233,scope='Only custom normal representation corrected; all source69 geometry/UV/material roles and plant signatures exact. Native review, contact and full AAA remain incomplete.')
    except Exception:r.update(result='SOURCE70_NORMAL_SAVE_FAILED',error=traceback.format_exc());raise
    finally:
        bpy.ops.wm.open_mainfile(filepath=str(S),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty;r.update(source69_restored_clean=True,elapsed=time.monotonic()-start);(H/'source-manifest.json').write_text(json.dumps(r,indent=2)+'\n')
    return r
