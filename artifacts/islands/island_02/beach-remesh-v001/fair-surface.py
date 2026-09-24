"""Solve a continuous minimum-curvature sediment grade with hard surface bounds."""
from pathlib import Path
import numpy as np,json,hashlib,time
from scipy import sparse
from scipy.sparse.linalg import spsolve
H=Path(__file__).parent;c=json.loads((H/'design-config.json').read_text());p=dict(np.load(H/'raw-refined-proposal.npz'));v=p['original_vertices'].astype(float);f=p['faces'];guide=p['vertices'][:,2].astype(float);N=len(v);start=time.monotonic()
xy=v[:,:2];t=xy[f];a=t[:,1]-t[:,0];b=t[:,2]-t[:,0];area2=np.abs(a[:,0]*b[:,1]-a[:,1]*b[:,0]);assert np.all(area2>1e-10)
mass=np.zeros(N)
for j in range(3):np.add.at(mass,f[:,j],area2/6)
rr=[];cc=[];ww=[]
for j in range(3):
 u=t[:,(j+1)%3]-t[:,j];w=t[:,(j+2)%3]-t[:,j];cot=np.einsum('fi,fi->f',u,w)/area2/2;i=f[:,(j+1)%3];k=f[:,(j+2)%3]
 for r,col,val in [(i,i,cot),(k,k,cot),(i,k,-cot),(k,i,-cot)]:rr.extend(r);cc.extend(col);ww.extend(val)
K=sparse.csr_matrix((ww,(rr,cc)),shape=(N,N));Q=(sparse.diags(mass)+c['thin_plate_weight_m4']*(K.T@sparse.diags(1/np.maximum(mass,1e-12))@K)).tocsc();rhs=mass*guide
x=v[:,0];y=-v[:,1];z=v[:,2];fixed=(y<=c['route_unchanged_y_m'])|(z>=0)|((abs(x)<=3)&(y>=234));fixed[p['boundary_vertices']]=True
route_faces=(-v[f,1]).min(1)<=c['route_unchanged_y_m'];fixed[np.unique(f[route_faces])]=True
rect=c['protected_bed_rectangle_m'];tx=x[f];ty=y[f];cross=(tx.min(1)<=rect[1][0])&(tx.max(1)>=rect[0][0])&(ty.min(1)<=rect[1][1])&(ty.max(1)>=rect[0][1]);protected=np.unique(f[cross])
upper=np.minimum(z,c['submerged_vertex_ceiling_m']);upper[:]=c['submerged_vertex_ceiling_m'];upper[protected]=c['protected_bed_ceiling_m']
assert np.all(z[protected[fixed[protected]]]<=c['protected_bed_ceiling_m']+1e-6),'Fixed shore and desired berth overlap; do not weaken the envelope'
active=np.zeros(N,bool);out=z.copy();history=[]
for iteration in range(60):
 locked=fixed|active;free=np.flatnonzero(~locked);lock=np.flatnonzero(locked);out[fixed]=z[fixed];out[active]=upper[active]
 out[free]=spsolve(Q[free][:,free],rhs[free]-Q[free][:,lock]@out[lock])
 violation=(out>upper+1e-7)&~locked
 grad=Q@out-rhs;release=active&(grad>1e-6)
 history.append(dict(iteration=iteration,active=int(active.sum()),violations=int(violation.sum()),release=int(release.sum()),elapsed_s=time.monotonic()-start))
 if not violation.any() and not release.any():break
 active[violation]=True;active[release]=False
else:raise AssertionError(('Active set did not converge',history))
new=v.astype(np.float32);new[:,2]=out.astype(np.float32)
assert np.array_equal(new[fixed],p['original_vertices'][fixed]) and np.all(new[protected,2]<=c['protected_bed_ceiling_m']+1e-6)
p['vertices']=new;p['changed_vertices']=np.flatnonzero(new[:,2]!=p['original_vertices'][:,2]);np.savez_compressed(H/'patch-proposal.npz',**p)
r=dict(result='CONSTRAINED_FAIR_SEDIMENT_PROPOSAL',proposal_sha256=hashlib.sha256((H/'patch-proposal.npz').read_bytes()).hexdigest(),vertices=N,faces=len(f),changed_vertices=len(p['changed_vertices']),fixed_vertices=int(fixed.sum()),whole_channel_triangle_vertices=len(protected),bed_ceiling_m=c['protected_bed_ceiling_m'],maximum_protected_vertex_z_m=float(new[protected,2].max()),maximum_raise_m=float((new[:,2]-v[:,2]).max()),maximum_lower_m=float((v[:,2]-new[:,2]).max()),history=history,scope='Source-space constrained height optimization on conforming refinement; no source asset mutation or native proof.',whole_goal_accepted=False)
(H/'fair-review.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
