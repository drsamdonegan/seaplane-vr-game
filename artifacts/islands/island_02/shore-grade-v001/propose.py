"""Broad constrained sediment fairing on the freshly inspected source mesh."""
from pathlib import Path
import json, hashlib, time
import numpy as np
from scipy import sparse
from scipy.sparse.linalg import spsolve
from scipy.spatial import cKDTree
H=Path(__file__).parent
d=np.load(H/'terrain-before.npz');whole=d['vertices'];source_faces=d['faces'];source_materials=d['materials']
ref=dict(np.load(H/'refined-input.npz'));ids=ref['global_vertex_ids'];mapping=np.concatenate([ids,np.arange(len(whole),len(whole)+len(ref['vertices'])-len(ids))]);f=ref['faces'];v=ref['original_vertices'].astype(float);N=len(v);boundary=ref['boundary_vertices']
keep=np.ones(len(source_faces),bool);keep[ref['source_faces']]=False
outside=np.unique(source_faces[keep]);fixed=np.isin(mapping,outside)|(v[:,2]>=-.25);fixed[boundary]=True
distance=cKDTree(v[fixed,:2]).query(v[:,:2])[0]
def smooth(a,b,x):
    q=np.clip((x-a)/(b-a),0,1);return q*q*(3-2*q)
limit=3.0*smooth(0,8,distance)*smooth(160,180,-v[:,1])
fixed|=limit<1e-6
t=v[f,:2];a=t[:,1]-t[:,0];b=t[:,2]-t[:,0];area2=np.abs(a[:,0]*b[:,1]-a[:,1]*b[:,0]);assert np.all(area2>1e-10)
mass=np.zeros(N)
for j in range(3):np.add.at(mass,f[:,j],area2/6)
rr=[];cc=[];ww=[]
for j in range(3):
    u=t[:,(j+1)%3]-t[:,j];w=t[:,(j+2)%3]-t[:,j];cot=np.einsum('fi,fi->f',u,w)/area2/2;i=f[:,(j+1)%3];k=f[:,(j+2)%3]
    rr.extend([i,k,i,k]);cc.extend([i,k,k,i]);ww.extend([cot,cot,-cot,-cot])
K=sparse.csr_matrix((np.concatenate(ww),(np.concatenate(rr),np.concatenate(cc))),shape=(N,N))
weight=4096.0
Q=(sparse.diags(mass)+weight*(K.T@sparse.diags(1/np.maximum(mass,1e-12))@K)).tocsc()
z=v[:,2];rhs=mass*z;lower=z-limit;upper=z.copy();out=z.copy()
low=np.zeros(N,bool);high=np.zeros(N,bool);history=[];start=time.monotonic()
for iteration in range(160):
    locked=fixed|low|high;free=np.flatnonzero(~locked);lock=np.flatnonzero(locked)
    out[fixed|high]=z[fixed|high];out[low]=lower[low]
    out[free]=spsolve(Q[free][:,free],rhs[free]-Q[free][:,lock]@out[lock])
    grad=Q@out-rhs
    violation_low=(out<lower-1e-7)&~locked;violation_high=(out>upper+1e-7)&~locked
    release_low=low&(grad< -1e-5);release_high=high&(grad>1e-5)
    row=dict(iteration=iteration,low=int(violation_low.sum()),high=int(violation_high.sum()),release=int(release_low.sum()+release_high.sum()),elapsed_s=time.monotonic()-start);history.append(row)
    print(json.dumps(row),flush=True)
    if not any(x.any() for x in (violation_low,violation_high,release_low,release_high)):break
    low[release_low]=False;high[release_high]=False;low[violation_low]=True;high[violation_high]=True
else:raise AssertionError('Constrained solve failed to converge')
new=v.astype(np.float32);new[:,2]=np.clip(out,lower,upper).astype(np.float32);new[fixed]=ref['original_vertices'][fixed]
assert np.array_equal(new[boundary],ref['original_vertices'][boundary])
assert np.all(new[:,2]<=ref['original_vertices'][:,2])
vertices=np.concatenate([whole,new[len(ids):]]);vertices[ids]=new[:len(ids)];faces=np.concatenate([source_faces[keep],mapping[f]]);parents=np.concatenate([np.flatnonzero(keep),ref['parents']]);materials=source_materials[parents];cut=int(keep.sum());affected=np.arange(cut,len(faces));changed=np.concatenate([np.flatnonzero(vertices[:len(whole),2]!=whole[:,2]),np.arange(len(whole),len(vertices))]);assert np.array_equal(vertices[outside],whole[outside])
stats={};changed_tri=np.any(new[f,:,] != ref['original_vertices'][f],axis=(1,2))
for name,value in [('before',v),('after',new.astype(float))]:
    pts=value[f];n=np.cross(pts[:,1]-pts[:,0],pts[:,2]-pts[:,0]);angle=np.degrees(np.arctan2(np.linalg.norm(n[:,:2],axis=1),abs(n[:,2])));stats[name]=dict(p50=float(np.percentile(angle[changed_tri],50)),p95=float(np.percentile(angle[changed_tri],95)),maximum=float(angle[changed_tri].max()))
ref['vertices']=new;ref['mapping']=mapping;ref['fixed_vertices']=np.flatnonzero(fixed)
np.savez_compressed(H/'grade-patch.npz',**ref)
np.savez_compressed(H/'proposal.npz',vertices=vertices,faces=faces,materials=materials,parents=parents,changed_vertices=changed,affected_faces=affected,unchanged_face_count=cut)
r=dict(result='BROAD_LOWER_ONLY_GRADE_PROPOSAL',source_inspection=json.loads((H/'source-inspection.json').read_text()),patch_vertices=N,patch_faces=len(f),changed_vertices=len(changed),affected_faces=len(affected),maximum_lowering_m=float((ref['original_vertices'][:,2]-new[:,2]).max()),thin_plate_weight_m4=weight,slopes_degrees=stats,no_raises=True,dry_beach_exact=True,outside_faces_exact=True,refinement_parent_xy_materials_exact=True,added_vertices=len(new)-len(ids),boundary_exact=True,history=history,proposal_sha256=hashlib.sha256((H/'proposal.npz').read_bytes()).hexdigest(),scope='Offline proposal from freshly MCP-inspected source. Needs neutral, contact and native review; not a promoted asset.',whole_goal_accepted=False)
(H/'proposal-review.json').write_text(json.dumps(r,indent=2)+'\n')
print(json.dumps({k:v for k,v in r.items() if k not in ['source_inspection','history']}))
