"""Project the broad slope onto orientation-preserving linear face constraints.

Only X changes, so each triangle normal's dot with its original normal is
affine in its three X displacements. Clamp to the original outward-only range;
dry and central-corridor vertices have zero range. No acceptance guard relaxed.
"""
from pathlib import Path
import numpy as np,json,hashlib
H=Path(__file__).parent
q=np.load(H/'rejected-refinement.npz');v=q['before'].copy();f=q['faces'];w=q['weights'];target=np.sign(v[:,0])*8*w;d=target.copy();lo=np.minimum(target,0);hi=np.maximum(target,0)
affected=np.flatnonzero(np.any(w[f]>0,axis=1));tri=f[affected];a=v[tri];n=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);area2=(n*n).sum(1);ex=np.array([1.,0,0]);g1=(n*np.cross(ex,a[:,2]-a[:,0])).sum(1);g2=(n*np.cross(a[:,1]-a[:,0],ex)).sum(1);g=np.column_stack([-g1-g2,g1,g2])/area2[:,None];free=(w[tri]>0);gfree=g*free;history=[]
assert np.all(area2>1e-24)
for iteration in range(2000):
 ratios=1+(g*d[tri]).sum(1);bad=np.flatnonzero(ratios<.1);history.append(dict(iteration=iteration,violations=len(bad),minimum_ratio=float(ratios.min())))
 if not len(bad):break
 # Sparse sequential projections let adjacent triangles see the latest update.
 for row in bad:
  ids=tri[row];coeff=gfree[row];value=1+g[row]@d[ids]
  if value>=.1:continue
  original=d[ids].copy();left=0.;right=(.12-value)/max(coeff@coeff,1e-30)
  def step(t):return np.clip(original+t*coeff,lo[ids],hi[ids])
  while 1+g[row]@step(right)<.12:right*=2
  for _ in range(30):
   middle=(left+right)*.5
   if 1+g[row]@step(middle)<.12:left=middle
   else:right=middle
  d[ids]=step(right)
else:
 (H/'constraint-rejection.json').write_text(json.dumps(history,indent=2)+'\n');raise AssertionError(('Projection did not converge',history[-1]))
out=v.copy();out[:,0]+=d;vb=(out*np.array([1,-1,1])).astype(np.float32);before=(v*np.array([1,-1,1])).astype(np.float32)
aa=before[tri].astype(float);bb=vb[tri].astype(float);na=np.cross(aa[:,1]-aa[:,0],aa[:,2]-aa[:,0]);nb=np.cross(bb[:,1]-bb[:,0],bb[:,2]-bb[:,0]);ratio=(na*nb).sum(1)/(na*na).sum(1);assert ratio.min()>0,ratio.min()
assert np.array_equal(vb[w==0],before[w==0]);assert np.array_equal(vb[:,1:],before[:,1:]);assert np.array_equal(vb[np.abs(before[:,0])<=11],before[np.abs(before[:,0])<=11]);assert np.array_equal(vb[before[:,2]>=-.8],before[before[:,2]>=-.8])
np.savez_compressed(H/'proposal-closed.npz',vertices=vb,before=before,faces=f,parent=q['parent'],refined_faces=q['refined_faces'],barycentric=q['barycentric'],affected_faces=affected,weights=w)
with (H/'proposal-closed.npz').open('rb') as stream:digest=hashlib.file_digest(stream,'sha256').hexdigest()
result=dict(result='SUBMERGED_PASSAGE_SLOPE_CONSTRAINED_PROPOSAL',proposal_sha256=digest,vertices=len(vb),triangles=len(f),affected_faces=len(affected),central_abs_x_11m_exact=True,dry_geometry_exact=True,y_and_z_exact=True,no_orientation_reversals=True,minimum_float32_normal_ratio=float(ratio.min()),maximum_recess_m=float(abs(d).max()),constraint_adjusted_vertices=int((abs(d-target)>1e-8).sum()),maximum_constraint_adjustment_m=float(abs(d-target).max()),iterations=history,whole_goal_accepted=False,scope='Numerical proposal only; no source or native authoring yet. X-only outward recess across full submerged passage supports. Stronger0.1face orientation ratio target, exact dry surface/central22m corridor.')
(H/'proposal-closed.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='iterations'}))
