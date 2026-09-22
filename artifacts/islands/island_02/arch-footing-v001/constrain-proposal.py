"""Project the bounded layered relief onto orientation-preserving linear face constraints.

Only Y changes, so each triangle normal's dot with its original normal is
affine in its three Y displacements. Clamp to the original outward-only range;
dry and central-corridor vertices have zero range. No acceptance guard relaxed.
"""
from pathlib import Path
import numpy as np,json,hashlib
H=Path(__file__).parent
q=np.load(H/'refinement.npz');v=q['before'].copy();f=q['faces'];w=q['weights'];cfg=json.loads((H/'relief-config.json').read_text());# Preserve entire faces crossing the corridor, including coarse underside-cap faces.
t=v[f];crossing=(t[:,:,0].min(1)<11)&(t[:,:,0].max(1)>-11);pin=np.unique(f[crossing]);free_pins=pin[w[pin]>0];w[pin]=0
(H/'corridor-pins.json').write_text(json.dumps(dict(result='CORRIDOR_FACE_PROTECTION_RETAINED',additional_pinned_vertices=len(free_pins),indices=free_pins.tolist(),reason='Initial numerical guard found27coarse underside-cap faces with15movable vertices crossing the corridor. Pin those vertices; retain the same full-face guard. No source mutation occurred.'),indent=2)+'\n')
target=cfg['amplitude_m']*w;d=target.copy();lo=np.minimum(target,0);hi=np.maximum(target,0)
affected=np.flatnonzero(np.any(w[f]>0,axis=1));tri=f[affected];a=v[tri];n=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);area2=(n*n).sum(1);ex=np.array([0.,1,0]);g1=(n*np.cross(ex,a[:,2]-a[:,0])).sum(1);g2=(n*np.cross(a[:,1]-a[:,0],ex)).sum(1);g=np.column_stack([-g1-g2,g1,g2])/area2[:,None];free=(w[tri]>0);gfree=g*free;history=[]
assert np.all(area2>1e-24)
assert not np.any((a[:,:,0].min(1)<11)&(a[:,:,0].max(1)>-11)), 'Affected face crosses protected22m corridor'
from scipy.sparse import coo_matrix,vstack
from scipy.optimize import linprog
free_ids=np.flatnonzero(w>0);remap=np.full(len(v),-1,np.int32);remap[free_ids]=np.arange(len(free_ids));columns=remap[tri];valid=columns>=0
row_ids=np.broadcast_to(np.arange(len(tri))[:,None],tri.shape)
values=-g*np.sign(target[tri]);matrix=coo_matrix((values[valid],(row_ids[valid],columns[valid])),shape=(len(tri),len(free_ids))).tocsr()
# Linear program maximizes retained requested displacement within every face's
# orientation half-space and each vertex's outward-only, protected bounds.
edges=np.unique(np.sort(np.concatenate([tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]]),axis=1),axis=0);distance=np.linalg.norm(v[edges[:,1]]-v[edges[:,0]],axis=1);assert np.all(distance>0)
selected=set();history=[];rhs=np.full(len(tri),.88)
for iteration in range(100):
 solution=linprog(-np.ones(len(free_ids)),A_ub=matrix,b_ub=rhs,bounds=np.column_stack([np.zeros(len(free_ids)),abs(target[free_ids])]),method='highs')
 assert solution.success,solution.message
 d[:]=0;d[free_ids]=solution.x*np.sign(target[free_ids]);ratios=1+(g*d[tri]).sum(1);assert ratios.min()>.119999,ratios.min()
 gradients=abs(d[edges[:,1]]-d[edges[:,0]])/distance;bad=np.flatnonzero(gradients>4.50001)
 history.append(dict(iteration=iteration,orientation_minimum=float(ratios.min()),max_gradient=float(gradients.max()),new_gradient_constraints=len(bad),retained_total_m=float(abs(d).sum())))
 if not len(bad):break
 fresh=[int(i) for i in bad if int(i) not in selected];assert fresh
 selected.update(fresh);ee=edges[fresh];cc=remap[ee];valid=cc>=0;rr=np.broadcast_to(np.arange(len(ee))[:,None],ee.shape);coef=np.column_stack([-np.sign(target[ee[:,0]]),np.sign(target[ee[:,1]])]);extra=coo_matrix((coef[valid],(rr[valid],cc[valid])),shape=(len(ee),len(free_ids))).tocsr();matrix=vstack([matrix,extra,-extra],format='csr');rhs=np.concatenate([rhs,4.5*distance[fresh],4.5*distance[fresh]])
else:raise AssertionError('Gradient constraints failed to converge')
out=v.copy();out[:,1]+=d;vb=(out*np.array([1,-1,1])).astype(np.float32);before=(v*np.array([1,-1,1])).astype(np.float32)
aa=before[tri].astype(float);bb=vb[tri].astype(float);na=np.cross(aa[:,1]-aa[:,0],aa[:,2]-aa[:,0]);nb=np.cross(bb[:,1]-bb[:,0],bb[:,2]-bb[:,0]);ratio=(na*nb).sum(1)/(na*na).sum(1);assert ratio.min()>0,ratio.min()
assert np.array_equal(vb[w==0],before[w==0]);assert np.array_equal(vb[:,[0,2]],before[:,[0,2]]);assert np.array_equal(vb[np.abs(before[:,0])<=11],before[np.abs(before[:,0])<=11]);assert np.array_equal(vb[before[:,2]>=-.8],before[before[:,2]>=-.8])
np.savez_compressed(H/'proposal-closed.npz',vertices=vb,before=before,faces=f,parent=q['parent'],refined_faces=q['refined_faces'],barycentric=q['barycentric'],affected_faces=affected,weights=w)
with (H/'proposal-closed.npz').open('rb') as stream:digest=hashlib.file_digest(stream,'sha256').hexdigest()
result=dict(result='SUBMERGED_ARCH_FOOTING_CONSTRAINED_PROPOSAL',proposal_sha256=digest,vertices=len(vb),triangles=len(f),affected_faces=len(affected),central_abs_x_11m_exact=True,dry_geometry_exact=True,x_and_z_exact=True,no_orientation_reversals=True,minimum_float32_normal_ratio=float(ratio.min()),maximum_lagoonward_extension_m=float(abs(d).max()),maximum_displacement_gradient=float(gradients.max()),constraint_adjusted_vertices=int((abs(d-target)>1e-8).sum()),maximum_constraint_adjustment_m=float(abs(d-target).max()),iterations=history,whole_goal_accepted=False,scope='Numerical proposal only; no source or native authoring yet. Lagoonward underwater buttress extension on continuous existing geometry. 0.12face orientation ratio target, exact dry surface/central22m corridor.')
(H/'proposal-closed.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='iterations'}))
