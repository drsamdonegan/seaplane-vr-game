"""Read-only coarse-array proposal: fair connected wall and bed together in3D."""
from pathlib import Path
import numpy as np,json,hashlib
H=Path(__file__).parent;Q=H.with_name('arch-corner-study-v001');d=np.load(Q/'prototype02-arrays.npz');before=d['before'];f=d['faces'];v=before.copy();n0=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);area0=np.linalg.norm(n0,axis=1)
def smooth(a):a=np.clip(a,0,1);return a*a*(3-2*a)
x,y,z=before.T;depth=-z;w=smooth((depth-.25)/2.75)*smooth((18-depth)/5)*smooth((abs(x)-11.3)/2.7)*(1-smooth((abs(x)-30)/8))*smooth((y-68)/10)*(1-smooth((y-108)/17))
# Pin whole faces touching the taxi corridor, all dry vertices, and all crop edges.
central=np.any(abs(before[f,0])<=11.3,axis=1);w[np.unique(f[central])]=0
edges=np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1);e,count=np.unique(edges,axis=0,return_counts=True);w[np.unique(e[count!=2])]=0
direct=np.concatenate([e,e[:,::-1]]);length=np.linalg.norm(before[direct[:,0]]-before[direct[:,1]],axis=1);ew=1/np.maximum(length,.2);den=np.bincount(direct[:,0],weights=ew,minlength=len(v));history=[]
for iteration in range(120):
 mean=np.column_stack([np.bincount(direct[:,0],weights=ew*v[direct[:,1],j],minlength=len(v))/np.maximum(den,1e-9) for j in range(3)]);delta=(mean-v)*(.35*w[:,None]);mag=np.linalg.norm(delta,axis=1);delta*=np.minimum(1,.18/np.maximum(mag,1e-9))[:,None]
 # Backtrack only incident trial steps when a coarse face reverses/collapses.
 weight=np.ones(len(v));blocked=0
 for attempt in range(24):
  trial=(v+delta*weight[:,None]).astype(np.float32).astype(float);t=trial[f];nn=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);ratio=(nn*n0).sum(1)/np.maximum(area0**2,1e-30);bad=ratio<.06
  if not bad.any():break
  ids=np.unique(f[bad]);weight[ids]*=.4;blocked+=len(ids)
 else:raise RuntimeError('Coarse orientation guard could not converge')
 v=trial
 if iteration%10==0:history.append(dict(iteration=iteration,maximum_step_m=float(np.linalg.norm(delta*weight[:,None],axis=1).max()),guarded_vertices=blocked))
change=np.linalg.norm(v-before,axis=1);assert np.array_equal(v[w==0],before[w==0]);assert np.array_equal(v[before[:,2]>=-.25],before[before[:,2]>=-.25]);assert np.array_equal(v[np.unique(f[central])],before[np.unique(f[central])]);assert change.max()>.5
np.savez_compressed(H/'proposal.npz',before=before,after=v,faces=f,weights=w)
def sha(p):
 with p.open('rb') as s:return hashlib.file_digest(s,'sha256').hexdigest()
record=dict(result='COUPLED_WALL_BED_FAIRING_PROPOSED',control_arrays_sha256=sha(Q/'prototype02-arrays.npz'),proposal_sha256=sha(H/'proposal.npz'),vertices=len(v),triangles=len(f),changed_vertices=int(np.count_nonzero(change)),maximum_displacement_m=float(change.max()),maximum_z_shift_m=float(abs(v[:,2]-before[:,2]).max()),dry_above_minus25cm_exact=True,whole_faces_touching_central22_6m_exact=True,crop_boundaries_exact=True,minimum_orientation_ratio=float(ratio.min()),history=history,scope='Coarse shape hypothesis only. Both wall and adjoining bed/caps may move inXYZ. No source asset changed yet. Not full-resolution topology, normals, collision or visual acceptance.',whole_goal_accepted=False)
(H/'proposal.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps({k:q for k,q in record.items() if k!='history'}))
