from pathlib import Path
import bpy,numpy as np,json,runpy,os
H=Path(__file__).parent;S=H.with_name('cliff-cage-v069')/'DriftwoodCove_AngularStudy.blend'
def run():
    assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==S.resolve()
    G=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'));arr=G['array'];m=bpy.data.objects['SM_Island02_Continuous69'].data
    v=arr(m.vertices,'co',3,np.float32);f=arr(m.loops,'vertex_index',1,np.int32).reshape(-1,3);n=arr(m.corner_normals,'vector',3,np.float32).reshape(-1,3,3);angle=[]
    for a in range(0,len(f),100000):
        p=v[f[a:a+100000]].astype(float);gn=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);gn/=np.linalg.norm(gn,axis=1)[:,None];cn=n[a:a+100000].astype(float);cn/=np.linalg.norm(cn,axis=2)[:,:,None];angle.append(np.degrees(np.arccos(np.clip((cn*gn[:,None]).sum(2),-1,1))))
    angle=np.concatenate(angle);ids=np.argwhere(angle>8.01);np.savez_compressed(H/'saved69-corner-normal-diagnosis.npz',angles_degrees=angle,bad_corner_indices=ids)
    result=dict(result='SAVED69_ACTUAL_CORNER_NORMAL_DIAGNOSIS',pid=os.getpid(),finite=bool(np.isfinite(n).all()),length_range=[float(np.linalg.norm(n,axis=2).min()),float(np.linalg.norm(n,axis=2).max())],angle_quantiles=np.quantile(angle,[0,.5,.9,.99,.999,1]).tolist(),corners_over_8_01=len(ids),worst_indices=np.argwhere(angle>=angle.max()-1e-6).tolist(),attributes=[dict(name=a.name,type=a.data_type,domain=a.domain) for a in m.attributes],source_unchanged=not bpy.data.is_dirty)
    (H/'normal-audit-initial.json').write_text(json.dumps(result,indent=2)+'\n');return result
