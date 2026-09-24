"""Numerical preview only: recess submerged inner arch corners into the rock mass.

Must be authored/inspected through Blender MCP, transferred and reviewed in Unreal
before it can replace any source or runtime asset. This script changes no scene.
"""
from pathlib import Path
import json,hashlib
import numpy as np
H=Path(__file__).parent;S=H.with_name('shoreline-form-v001')
d=np.load(S/'terrain-before.npz');f=d['faces'];m=d['materials'];old=np.load(S/'proposal.npz')['vertices'];v=old.astype(np.float64)*[1,-1,1]
def smooth(t):
 t=np.clip(t,0,1);return t*t*(3-2*t)
# These positions come from the measured horizontal sections, not reference scale.
# Both displacement axes point into the solid corner, enlarging navigable water.
x,y,z=v.T;side=np.sign(x);cx=np.where(x<0,-14.3,14.1);cy=np.where(x<0,94.0,97.0)
rad=np.sqrt(((x-cx)/12)**2+((y-cy)/13)**2)
w=(1-smooth(rad))*smooth((-z-1.0)/4)*(1-smooth((-z-10)/8))
# Never move a face that crosses the protected waterline or an unrelated material.
fixed_faces=(v[f,2].max(1)>=-0.8)|(~np.isin(m,[0,4]))
fixed=np.zeros(len(v),bool);fixed[np.unique(f[fixed_faces])]=True;w[fixed]=0
from scipy.spatial import cKDTree
possible=np.flatnonzero(w>0)
boundary=np.flatnonzero(fixed&(abs(x)<45)&(y>65)&(y<120)&(z>-24)&(z<4))
distance=cKDTree(v[boundary]).query(v[possible],workers=1)[0]
w[possible]*=smooth((distance-.3)/3)
delta=np.column_stack((side*2.2*w,-1.7*w,np.zeros(len(v))))
new=((v+delta)*[1,-1,1]).astype(np.float32);changed=np.flatnonzero(np.any(new!=old,axis=1));affected=np.flatnonzero(np.any(np.isin(f,changed),axis=1))
a=old[f[affected]].astype(np.float64);b=new[f[affected]].astype(np.float64)
na=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);nb=np.cross(b[:,1]-b[:,0],b[:,2]-b[:,0]);dots=np.sum(na*nb,axis=1);nonzero=np.linalg.norm(na,axis=1)>1e-12
bad=affected[nonzero&(dots<=0)]
assert len(changed)>0 and np.array_equal(old[fixed],new[fixed]) and np.array_equal(old[:,2],new[:,2])
assert not np.any(fixed_faces[affected]);assert np.all(np.abs(new[changed,0])>=np.abs(old[changed,0]));assert not np.any(np.abs(new[changed,0])<11)
result=dict(result='CORNER_PROPOSAL_ONLY' if not len(bad) else 'CORNER_PROPOSAL_REJECTED_FLIPS',authored_in_blender=False,native_visual_acceptance=False,changed_vertices=len(changed),affected_faces=len(affected),flipped_faces=bad.tolist(),all_faces_reaching_above_minus_0_8m_exact=True,z_topology_materials_exact=True,central_abs_x_below_11m_exact=True,maximum_displacement_m=float(np.linalg.norm(new[changed]-old[changed],axis=1).max()),changed_bounds_local_m=[(new[changed]*[1,-1,1]).min(0).tolist(),(new[changed]*[1,-1,1]).max(0).tolist()],whole_goal_accepted=False)
np.savez_compressed(H/'corner-proposal.npz',vertices=new,changed_vertices=changed,affected_faces=affected)
with (H/'corner-proposal.npz').open('rb') as stream:result['proposal_sha256']=hashlib.file_digest(stream,'sha256').hexdigest()
(H/'corner-proposal.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
