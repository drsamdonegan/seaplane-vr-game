"""Fair the displacement on the actual irregular mesh, with fixed boundary and no raises."""
from pathlib import Path
import numpy as np,json,hashlib
from scipy import sparse
from scipy.sparse.linalg import spsolve
H=Path(__file__).parent;P=H.with_name('beach-remesh-v001');p=dict(np.load(H/'study02-retreat-patch.npz'));v=p['original_vertices'].astype(float);f=p['faces'];N=len(v)
guide=v[:,2]-p['vertices'][:,2];fixed=guide<=0;xy=v[:,:2];t=xy[f];a=t[:,1]-t[:,0];b=t[:,2]-t[:,0];area2=np.abs(a[:,0]*b[:,1]-a[:,1]*b[:,0]);mass=np.zeros(N)
for j in range(3):np.add.at(mass,f[:,j],area2/6)
rr=[];cc=[];ww=[]
for j in range(3):
 u=t[:,(j+1)%3]-t[:,j];w=t[:,(j+2)%3]-t[:,j];cot=np.einsum('fi,fi->f',u,w)/area2/2;i=f[:,(j+1)%3];k=f[:,(j+2)%3]
 for r,c,val in [(i,i,cot),(k,k,cot),(i,k,-cot),(k,i,-cot)]:rr.extend(r);cc.extend(c);ww.extend(val)
K=sparse.csr_matrix((ww,(rr,cc)),shape=(N,N));weight=4.0;Q=(sparse.diags(mass)+weight*(K.T@sparse.diags(1/np.maximum(mass,1e-12))@K)).tocsc();rhs=mass*guide;active_low=np.zeros(N,bool);active_high=np.zeros(N,bool);d=np.zeros(N);history=[]
for iteration in range(60):
 locked=fixed|active_low|active_high;free=np.flatnonzero(~locked);lock=np.flatnonzero(locked);d[fixed|active_low]=0;d[active_high]=.65;d[free]=spsolve(Q[free][:,free],rhs[free]-Q[free][:,lock]@d[lock]);grad=Q@d-rhs
 low=(d< -1e-8)&~locked;high=(d>.65+1e-8)&~locked;release_low=active_low&(grad< -1e-6);release_high=active_high&(grad>1e-6)
 history.append(dict(iteration=iteration,low=int(low.sum()),high=int(high.sum()),released=int(release_low.sum()+release_high.sum())))
 if not any(x.any() for x in (low,high,release_low,release_high)):break
 active_low[release_low]=False;active_high[release_high]=False;active_low[low]=True;active_high[high]=True
else:raise AssertionError(history)
new=p['original_vertices'].copy();new[:,2]=(v[:,2]-np.clip(d,0,.65)).astype(np.float32);assert np.all(new[:,2]<=p['original_vertices'][:,2]);p['vertices']=new
base=dict(np.load(P/'proposal.npz'));vertices=base['vertices'].copy();vertices[p['mapping']]=new;changed=np.flatnonzero(np.any(vertices!=base['vertices'],axis=1));affected=np.flatnonzero(np.isin(base['faces'],changed).any(axis=1));stats={}
mask=np.any(new[f]!=p['original_vertices'][f],axis=(1,2))
for name,value in [('before',p['original_vertices']),('after',new)]:
 tri=value[f].astype(float);n=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);angles=np.degrees(np.arctan2(np.linalg.norm(n[:,:2],axis=1),n[:,2]));stats[name]=dict(p50=float(np.percentile(angles[mask],50)),p95=float(np.percentile(angles[mask],95)),maximum=float(angles[mask].max()))
r=dict(result='FAIRED_RETREAT_STUDY',maximum_lowering_m=float((p['original_vertices'][:,2]-new[:,2]).max()),changed_vertices=len(changed),affected_faces=len(affected),thin_plate_weight_m4=weight,history=history,slopes_degrees=stats,source_unmodified=True)
np.savez_compressed(H/'retreat-patch.npz',**p);np.savez_compressed(H/'proposal.npz',vertices=vertices,faces=base['faces'],materials=base['materials'],affected_faces=affected,changed_vertices=changed);r['proposal_sha256']=hashlib.sha256((H/'proposal.npz').read_bytes()).hexdigest();(H/'fair-review.json').write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8');print(json.dumps(r))
