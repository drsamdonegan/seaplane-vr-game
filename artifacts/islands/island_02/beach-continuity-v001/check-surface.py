"""Continuous triangle channel check and source tessellation diagnosis; no scene edits."""
from pathlib import Path
import json, hashlib
import numpy as np
H=Path(__file__).parent
d=np.load(H/'terrain-before.npz'); p=np.load(H/'proposal.npz')
v=d['vertices'].astype(float); f=d['faces']; new=p['vertices'].astype(float)
xy=v[:,:2]*[1,-1]; t=v[f]; n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
top=np.isin(d['materials'],[1,3])&(n[:,2]>0)
tx=xy[f,0];ty=xy[f,1]
ids=np.flatnonzero(top&(tx.min(1)<8)&(tx.max(1)>-8)&(ty.min(1)<230)&(ty.max(1)>199))

def clip(poly,axis,bound,sign):
 out=[]
 for a,b in zip(poly,poly[1:]+poly[:1]):
  da=(a[axis]-bound)*sign;db=(b[axis]-bound)*sign
  if da>=0:out.append(a)
  if (da>=0)!=(db>=0):out.append(a+(b-a)*(da/(da-db)))
 return out

rows=[]
for i in ids:
 # Both original and proposed heights interpolate over unchanged XY triangles.
 poly=[np.array([*xy[j],v[j,2],new[j,2]]) for j in f[i]]
 for axis,bound,sign in [(0,-8,1),(0,8,-1),(1,199,1),(1,230,-1)]:
  if poly:poly=clip(poly,axis,bound,sign)
 if len(poly)<3:continue
 a=np.array(poly)
 rows.append(dict(face=int(i),old_max_z_m=float(a[:,2].max()),new_max_z_m=float(a[:,3].max()),maximum_raise_m=float((a[:,3]-a[:,2]).max())))
intrusions=[r for r in rows if r['old_max_z_m']<=-2+1e-6 and r['new_max_z_m']>-2+1e-6]
affected=p['affected_faces'];q=xy[f[affected]];e=np.stack([q[:,1]-q[:,0],q[:,2]-q[:,1],q[:,0]-q[:,2]],axis=1)
length=np.linalg.norm(e,axis=2);area=np.abs(e[:,0,0]*(-e[:,2,1])-e[:,0,1]*(-e[:,2,0]))*.5
aspect=length.max(1)**2/np.maximum(2*area,1e-12)
worst=[]
for k in np.argsort(aspect)[-25:][::-1]:
 i=int(affected[k]);worst.append(dict(face=i,xy=xy[f[i]].tolist(),before_z=v[f[i],2].tolist(),after_z=new[f[i],2].tolist(),longest_plan_edge_m=float(length[k].max()),plan_aspect=float(aspect[k])))
r=dict(result='CONTINUOUS_SOURCE_SURFACE_DIAGNOSIS',proposal_sha256=hashlib.sha256((H/'proposal.npz').read_bytes()).hexdigest(),clipped_channel_triangles=len(rows),channel_bounds_m=[[-8,199],[8,230]],channel_maximum_z_m=max(a['new_max_z_m'] for a in rows),preexisting_shallower_channel_faces=sum(a['old_max_z_m']>-2+1e-6 for a in rows),new_two_metre_ceiling_intrusions=intrusions,affected_plan_edge_percentiles_m=np.percentile(length.max(1),[50,90,99,100]).tolist(),affected_plan_aspect_percentiles=np.percentile(aspect,[50,90,99,100]).tolist(),worst_plan_triangles=worst,whole_goal_accepted=False,scope='Exact affine triangle clipping in the provisional channel rectangle; not a dynamic berth, wave or native collision proof.')
(H/'surface-diagnosis.json').write_text(json.dumps(r,indent=2)+'\n')
print(json.dumps({k:value for k,value in r.items() if k!='worst_plan_triangles'}))
