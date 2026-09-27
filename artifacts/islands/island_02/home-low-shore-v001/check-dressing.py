"""Read-only support comparison at all nearby current native instance origins."""
from pathlib import Path
import numpy as np,json,gzip
from scipy.spatial.transform import Rotation
H=Path(__file__).parent;d=np.load(H/'proposal01.npz');a=d['previous_vertices'];b=d['vertices'];f=d['triangles'];w=json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes()));poses=[]
for ap,actor in w['actors'].items():
 for cp,c in actor['components'].items():
  if not c.get('instance_count') or not c.get('observable_render_eligible'):continue
  tr=c['world_transform'];rot=Rotation.from_quat(tr[3:7]);local=np.array(c['instance_local_transforms']);world=rot.apply(local[:,:3]*np.array(tr[7:10]))+np.array(tr[:3]);p=world*np.array([.01,-.01,.01]);p[:,1]-=90.25
  take=(p[:,0]>-126)&(p[:,0]<2)&(p[:,1]>41)&(p[:,1]<154)&(p[:,2]>-9)&(p[:,2]<3)
  for i in np.flatnonzero(take):poses.append(dict(actor=ap,label=actor['label'],component=cp,index=int(i),position_m=p[i].tolist()))
def height(v,f,positions):
 q=v[f];mn=q[:,:,:2].min(1);mx=q[:,:,:2].max(1);heights=[]
 for p in positions:
  xy=np.array(p[:2]);ix=((mn<=xy)&(mx>=xy)).all(1);t=q[ix];ab=t[:,1,:2]-t[:,0,:2];ac=t[:,2,:2]-t[:,0,:2];uv=xy-t[:,0,:2];det=ab[:,0]*ac[:,1]-ab[:,1]*ac[:,0];valid=abs(det)>1e-12;t=t[valid];ab=ab[valid];ac=ac[valid];uv=uv[valid];det=det[valid];s=(uv[:,0]*ac[:,1]-uv[:,1]*ac[:,0])/det;r=(ab[:,0]*uv[:,1]-ab[:,1]*uv[:,0])/det;inside=(s>=-1e-8)&(r>=-1e-8)&(s+r<=1+1e-8);z=t[:,0,2]+s*(t[:,1,2]-t[:,0,2])+r*(t[:,2,2]-t[:,0,2]);z=z[inside&(z<=p[2]+.5)];heights.append(float(z.max()) if len(z) else None)
 return heights
positions=[x['position_m'] for x in poses];old=height(a,f,positions);new=height(b,f,positions);changed=[];supported=0
for row,z0,z1 in zip(poses,old,new):
 if z0 is not None and abs(row['position_m'][2]-z0)<.5:
  supported+=1
  if z1 is None or abs(z1-z0)>.002:changed.append(dict(row,before=z0,after=z1))
report=dict(result='NEARBY_DRESSING_SUPPORT_SURVEY',nearby_instances=len(poses),original_rear_supported_instances=supported,changed_supports=changed,scope='Exact vertical triangle intersections at current native instance origins; visual and native contact review still required.')
(H/'dressing-support.json').write_text(json.dumps(report,indent=2));print(dict(nearby=len(poses),rear_supported=supported,changed=len(changed)))
