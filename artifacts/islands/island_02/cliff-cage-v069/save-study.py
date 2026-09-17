"""Persist the checked reduced candidate; no production promotion or root qualification."""
from pathlib import Path
import bpy,numpy as np,json,runpy,hashlib,time,os,traceback
H=Path(__file__).parent;O=H/'protected-v4'
SOURCE=H.with_name('cliff-cage-v067')/'DriftwoodCove_ContinuousStudy.blend';TARGET=H/'DriftwoodCove_AngularStudy.blend'
def write(n,r):(H/n).write_text(json.dumps(r,indent=2)+'\n')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def run():
    q=json.loads((O/'config.json').read_text());assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==SOURCE.resolve() and sha(SOURCE)==q['source_sha256']
    assert not TARGET.exists() and not (H/'source-manifest.json').exists()
    check=json.loads((O/'geometry-review.json').read_text());assert check['result']=='PROTECTED69V4_FINITE_GEOMETRY_PASS'
    G=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'));signature=G['signature']
    snapshot=runpy.run_path(str(SOURCE.parent/'save-study.py'))['plant_snapshot'];before=snapshot(signature)
    assert before==json.loads((SOURCE.parent/'source-readback.json').read_text())['plant_signatures']
    start=time.monotonic();r=dict(pid=os.getpid(),source_saved=False,native_accepted=False,production_promoted=False,full_AAA_complete=False)
    try:
        obj=runpy.run_path(str(H/'preview-protected-v4.py'))['build']();obj.name='SM_Island02_Continuous69';m=obj.data;m.name=obj.name
        obj['island02_revision']='angular-study-69-v4';obj['native_qualified']=False
        obj['qualification']='Finite source mesh screen only; full root contact, native/route/material/performance review pending'
        d=np.load(O/'candidate.npz');v=d['vertices'];f=d['triangles'];uv=np.empty((len(f),3,2),np.float32)
        tile=json.loads((H.with_name('massing-v035')/'authoring-config.json').read_text())['terrain']['uv_tile_m'];axes=np.array([[1,2],[0,2],[0,1]])
        for begin in range(0,len(f),100000):
            p=v[f[begin:begin+100000]];n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);axis=np.argmax(abs(n),axis=1);uv[begin:begin+len(p)]=np.take_along_axis(p,axes[axis,None,:],axis=2)/tile
        assert np.isfinite(uv).all();m.uv_layers.new(name='UVMap').data.foreach_set('uv',uv.ravel());m.update();bpy.context.view_layer.update()
        assert len(bpy.data.objects)==823 and snapshot(signature)==before
        sig=signature(obj);np.savez_compressed(H/'materials-uv.npz',material_indices=d['material_indices'],corner_uv=uv)
        write('source-save-progress.json',dict(stage='save_angular_candidate',pid=os.getpid(),triangles=len(f),elapsed=time.monotonic()-start))
        bpy.ops.wm.save_as_mainfile(filepath=str(TARGET),compress=True);r['source_saved']=True
        bpy.ops.wm.open_mainfile(filepath=str(TARGET),use_scripts=False,load_ui=False)
        assert not bpy.data.is_dirty and len(bpy.data.objects)==823
        assert signature(bpy.data.objects['SM_Island02_Continuous69'])==sig and snapshot(signature)==before
        write('source-readback.json',dict(terrain_signature=sig,plant_signatures=before))
        r.update(result='SOURCE69_ANGULAR_STUDY_SAVED_REOPENED',source=str(TARGET),source_sha256=sha(TARGET),source_bytes=TARGET.stat().st_size,parent67_sha256=q['source_sha256'],objects=823,plants=822,terrain_vertices=len(v),terrain_triangles=len(f),all822_plant_meshes_materials_and_poses_exact=True,source_save_reopen_exact=True,uv_method='New dominant geometric axis box projection',uv_tile_m=tile,material_slots=[x.name for x in bpy.data.objects['SM_Island02_Continuous69'].data.materials],normal_method='8degree clamped angle-weighted prototype custom corner normals; native/fan verification pending',geometry_variant='protected-v4',root_contact_complete=False,root_exposed_count=check['root_now_exposed'],pending=['Unreal appearance and source/render/collision correspondence','all full trunk-base seating including root565 changed sample','upper/exterior/arch and underwater profile art','route/jetty/shore clearance','normal and UV seam review','motion, measured performance and current package'])
    except Exception:r.update(result='SOURCE69_SAVE_FAILED',error=traceback.format_exc());raise
    finally:
        bpy.ops.wm.open_mainfile(filepath=str(SOURCE),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty and sha(SOURCE)==q['source_sha256'];r.update(source67_restored_clean=True,elapsed=time.monotonic()-start);write('source-manifest.json',r)
    return r
