"""Fit a smooth mesh-wide displacement with explicit positive plan-area constraints."""
from pathlib import Path
import numpy as np,json,hashlib,time
from scipy import sparse
from scipy.optimize import minimize,LinearConstraint,Bounds
H=Path(__file__).parent;start=time.monotonic();d=np.load(H/'terrain-before.npz');raw=np.load(H/'raw-warp.npz');v=d['vertices'];f=d['faces'];ids=raw['changed_vertices'];fi=raw['affected_faces'];n=len(ids)
index=np.full(len(v),-1,np.int32);index[ids]=np.arange(n);tri=f[fi];p=v[tri].astype(float)
area=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])[:,2];assert np.all(area>0)
coeff=np.stack([p[:,2,0]-p[:,1,0],p[:,0,0]-p[:,2,0],p[:,1,0]-p[:,0,0]],axis=1)/area[:,None]
cols=index[tri].reshape(-1);rows=np.repeat(np.arange(len(fi)),3);values=coeff.reshape(-1);keep=cols>=0
A=sparse.csr_matrix((values[keep],(rows[keep],cols[keep])),shape=(len(fi),n))
edges=np.unique(np.sort(np.concatenate([tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]]),axis=1),axis=0)
lr=[];lc=[];lv=[];den=np.zeros(n)
for a,b in np.concatenate([edges,edges[:,::-1]]):
 i=index[a];j=index[b]
 if i<0:continue
 w=1/max(np.linalg.norm(v[a,:2]-v[b,:2]),.15)**2;den[i]+=w
 if j>=0:lr.append(i);lc.append(j);lv.append(-w)
L=sparse.csr_matrix((lv,(lr,lc)),shape=(n,n))+sparse.diags(den)
L=sparse.diags(1/np.maximum(den,1e-10))@L
guide=(raw['vertices'][ids,1]-v[ids,1]).astype(float)
Q=(sparse.eye(n)+16*(L.T@L)).tocsc()
def objective(x):return float(.5*x@(Q@x)-guide@x)
def gradient(x):return Q@x-guide
history=[]
def progress(x,state):
 if state.niter%10==0:
  row=dict(iteration=int(state.niter),objective=float(state.fun),optimality=float(state.optimality),constraint_violation=float(state.constr_violation),seconds=time.monotonic()-start);history.append(row);print(json.dumps(row),flush=True)
result=minimize(objective,np.zeros(n),method='trust-constr',jac=gradient,hess=lambda x:Q,bounds=Bounds(np.zeros(n),np.full(n,4.)),constraints=[LinearConstraint(A,-.7,3.)],callback=progress,options=dict(maxiter=180,gtol=1e-7,xtol=1e-9,sparse_jacobian=True))
assert result.success,result.message
new=v.copy();new[ids,1]=(v[ids,1].astype(float)+result.x).astype(np.float32)
q=new[tri].astype(float);ratio=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])[:,2]/area
assert ratio.min()>.299 and ratio.max()<4.001 and np.array_equal(new[:,[0,2]],v[:,[0,2]])
assert np.array_equal(new[raw['fixed_vertices']],v[raw['fixed_vertices']])
changed=np.flatnonzero(new[:,1]!=v[:,1]);affected=np.flatnonzero(np.any(np.isin(f,changed),axis=1))
np.savez_compressed(H/'proposal.npz',vertices=new,changed_vertices=changed,affected_faces=affected)
report=dict(result='CONSTRAINED_PLAN_WARP_PROPOSAL',vertices=len(changed),faces=len(affected),maximum_displacement_m=float((new[:,1]-v[:,1]).max()),minimum_plan_area_ratio=float(ratio.min()),maximum_plan_area_ratio=float(ratio.max()),fit_rms_m=float(np.sqrt(np.mean((result.x-guide)**2))),laplacian_rms_before_m=float(np.sqrt(np.mean((L@guide)**2))),laplacian_rms_after_m=float(np.sqrt(np.mean((L@result.x)**2))),solver_success=bool(result.success),solver_message=str(result.message),solver_iterations=int(result.niter),solver_optimality=float(result.optimality),solver_constraint_violation=float(result.constr_violation),all_heights_exact=True,protected_vertices_exact=True,proposal_sha256=hashlib.sha256((H/'proposal.npz').read_bytes()).hexdigest(),elapsed_seconds=time.monotonic()-start,source_not_mutated=True,whole_goal_accepted=False)
(H/'solver-history.json').write_text(json.dumps(history,indent=2)+'\n');(H/'proposal-review.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
