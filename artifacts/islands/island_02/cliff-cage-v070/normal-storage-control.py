"""Check floating-point corner normal storage without saving or changing geometry."""
from pathlib import Path
import bpy,numpy as np,json,runpy,math,time
H=Path(__file__).parent;P=H.with_name('cliff-cage-v069');S=P/'DriftwoodCove_AngularStudy.blend'
def run():
    assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==S.resolve();assert not (H/'normal-storage-control.json').exists();start=time.monotonic();r={}
    try:
        G=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'));arr=G['array'];m=bpy.data.objects['SM_Island02_Continuous69'].data
        v=arr(m.vertices,'co',3,np.float32);f=arr(m.loops,'vertex_index',1,np.int32).reshape(-1,3)
        path=H.with_name('cliff-cage-v064')/'scan-beds-study.py';lib=runpy.run_path(str(path));code=path.read_text();a=code.index('def proto_normals');b=code.index('\ndef envelope',a);scope=dict(np=np,math=math,unit=lib['unit']);exec(code[a:b].replace('math.radians(14)','math.radians(8)'),scope);wanted=scope['proto_normals'](v,f)
        old=arr(m.corner_normals,'vector',3,np.float32).reshape(-1,3,3)
        m.attributes.remove(m.attributes['custom_normal']);m.attributes.new('custom_normal','FLOAT_VECTOR','CORNER').data.foreach_set('vector',wanted.ravel());m.update()
        actual=arr(m.corner_normals,'vector',3,np.float32).reshape(-1,3,3);diff=[];prior=[];angles=[]
        def angle(a,b):return np.degrees(np.arccos(np.clip((a*b).sum(-1)/np.maximum(np.linalg.norm(a,axis=-1)*np.linalg.norm(b,axis=-1),1e-20),-1,1)))
        for a in range(0,len(f),100000):
            w=wanted[a:a+100000].astype(float);now=actual[a:a+100000].astype(float);before=old[a:a+100000].astype(float);p=v[f[a:a+100000]].astype(float);gn=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);diff.append(angle(now,w));prior.append(angle(before,w));angles.append(angle(now,gn[:,None]))
        diff=np.concatenate(diff);prior=np.concatenate(prior);angles=np.concatenate(angles)
        r=dict(result='FLOAT_NORMAL_STORAGE_CONTROL_PASS' if diff.max()<.001 and angles.max()<8.01 else 'FLOAT_NORMAL_STORAGE_CONTROL_FAILED',prior_maximum_expected_error_degrees=float(prior.max()),float_maximum_expected_error_degrees=float(diff.max()),actual_maximum_face_deviation_degrees=float(angles.max()),corners_over_8_01=int((angles>8.01).sum()),normal_attribute_type=m.attributes['custom_normal'].data_type,geometry_unchanged=bool(np.array_equal(arr(m.vertices,'co',3,np.float32),v) and np.array_equal(arr(m.loops,'vertex_index',1,np.int32).reshape(-1,3),f)),source_saved=False)
    finally:
        bpy.ops.wm.open_mainfile(filepath=str(S),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty;r.update(source69_restored_clean=True,elapsed=time.monotonic()-start);(H/'normal-storage-control.json').write_text(json.dumps(r,indent=2)+'\n')
    return r
