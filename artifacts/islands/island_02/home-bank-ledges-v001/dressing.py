"""Transport supported dressing with its source triangle; preserve count, scale and rotation."""
from pathlib import Path
import numpy as np,json,gzip,hashlib
from scipy.spatial.transform import Rotation
H=Path(__file__).parent;P=H.with_name('home-bank-plants-v001')
cfg=json.loads((H/'ledges.json').read_text());stem=cfg['proposal_stem'];d=np.load(H/(stem+'.npz'));a=d['previous_vertices'];b=d['vertices'];f=d['triangles']
w=json.loads(gzip.decompress((H/'world-baseline.json.gz').read_bytes()))
q=a[f];mn=q[:,:,:2].min(1);mx=q[:,:,:2].max(1)
rows=[];inspected=0;supported=0
for ap,actor in w['actors'].items():
 for cp,c in actor['components'].items():
  if not c.get('instance_count') or not c.get('observable_render_eligible'):continue
  tr=np.array(c['world_transform']);rotation=Rotation.from_quat(tr[3:7]);poses=np.array(c['instance_local_transforms']);world=rotation.apply(poses[:,:3]*tr[7:10])+tr[:3]
  source=world*np.array([.01,-.01,.01]);source[:,1]-=90.25
  eligible=(source[:,0]>-90)&(source[:,0]<-25)&(source[:,1]>48)&(source[:,1]<108)&(source[:,2]>-2.5)&(source[:,2]<8.5)
  for i in np.flatnonzero(eligible):
   inspected+=1;p=source[i];xy=p[:2];ids=np.flatnonzero(((mn<=xy)&(mx>=xy)).all(1));t=q[ids]
   ab=t[:,1,:2]-t[:,0,:2];ac=t[:,2,:2]-t[:,0,:2];uv=xy-t[:,0,:2];det=ab[:,0]*ac[:,1]-ab[:,1]*ac[:,0];valid=abs(det)>1e-12
   ids=ids[valid];t=t[valid];ab=ab[valid];ac=ac[valid];uv=uv[valid];det=det[valid]
   s=(uv[:,0]*ac[:,1]-uv[:,1]*ac[:,0])/det;r=(ab[:,0]*uv[:,1]-ab[:,1]*uv[:,0])/det;inside=(s>=-1e-8)&(r>=-1e-8)&(s+r<=1+1e-8)
   z=t[:,0,2]+s*(t[:,1,2]-t[:,0,2])+r*(t[:,2,2]-t[:,0,2]);valid=inside&(z<=p[2]+.5)&(z>=p[2]-.5)
   if not valid.any():continue
   supported+=1;j=np.flatnonzero(valid)[np.argmax(z[valid])];face=int(ids[j]);weights=np.array([1-s[j]-r[j],s[j],r[j]]);delta=weights@(b[f[face]]-a[f[face]])
   if np.linalg.norm(delta)<.0001:continue
   new_world=world[i]+delta*np.array([100,-100,100]);new_local=rotation.inv().apply(new_world-tr[:3])/tr[7:10];new_pose=poses[i].copy();new_pose[:3]=new_local
   rows.append(dict(actor=ap,label=actor['label'],component=cp,index=int(i),old_transform=poses[i].tolist(),new_transform=new_pose.tolist(),old_world_cm=world[i].tolist(),new_world_cm=new_world.tolist(),source_triangle=face,source_barycentric=weights.tolist(),ground_height_m=float(z[j]),retained_origin_offset_m=float(p[2]-z[j]),shift_cm=float(np.linalg.norm(delta)*100)))
report=dict(result='TRIANGLE_SUPPORTED_DRESSING_PROPOSAL',source_authored=False,native_applied=False,proposal=stem,world_sha256=hashlib.sha256((H/'world-baseline.json.gz').read_bytes()).hexdigest(),inspected=inspected,supported=supported,moved=len(rows),max_shift_cm=max(x['shift_cm'] for x in rows),rows=rows)
(H/'dressing-proposal.json').write_text(json.dumps(report,indent=2));print({k:v for k,v in report.items() if k!='rows'})
