"""Check refinement creates no new open/nonmanifold edges; preserve the dry source surface."""
from pathlib import Path
import numpy as np,json,hashlib
H=Path(__file__).parent;S=H.with_name('shoreline-form-v001');q=np.load(H/'proposal-closed.npz');f=q['faces'];v=q['vertices'];before=q['before'];parents=q['parent'];refined=q['refined_faces'];bary=q['barycentric'];original=np.load(S/'terrain-before.npz')['faces'];ov=np.load(S/'proposal.npz')['vertices'];base=np.int64(len(v)+1)
def edges(f):
 a=f[:,[0,1,2]].astype(np.int64);b=f[:,[1,2,0]].astype(np.int64);return (np.minimum(a,b)*base+np.maximum(a,b)).ravel()
oldkeys,oldcounts=np.unique(edges(original),return_counts=True);keys,first,counts=np.unique(edges(f),return_index=True,return_counts=True);special=np.flatnonzero(counts!=2);bad=[]
for i in special:
 face=int(first[i]//3);j=int(first[i]%3);k=(j+1)%3;p=int(parents[face]);location=np.searchsorted(refined,face);bb=bary[location] if location<len(refined) and refined[location]==face else np.eye(3);zero=np.flatnonzero((abs(bb[j])<1e-10)&(abs(bb[k])<1e-10))
 if len(zero)!=1:bad.append(dict(edge=int(keys[i]),count=int(counts[i]),face=face,reason='New nonmanifold/open interior edge'));continue
 ids=[n for n in range(3) if n!=zero[0]];x,y=sorted(original[p,ids]);key=int(x)*base+int(y);index=np.searchsorted(oldkeys,key)
 if index>=len(oldkeys) or oldkeys[index]!=key or oldcounts[index]!=counts[i]:bad.append(dict(edge=int(keys[i]),count=int(counts[i]),face=face,reason='Changed source boundary valence'))
if bad:
 (H/'topology-rejection.json').write_text(json.dumps(dict(result='REJECTED_NEW_BOUNDARY_EDGES',unmatched=len(bad),examples=bad[:40]),indent=2)+'\n')
assert not bad,bad[:8]
t=v[f[refined]].astype(float);area=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1);assert np.all(area>1e-12)
unmoved=np.max(before[f[refined],2],axis=1)>-.799999;expected=np.einsum('ijk,ikl->ijl',bary[unmoved],ov[original[parents[refined[unmoved]]]]);dry_error=float(np.max(abs(expected-v[f[refined[unmoved]]])));assert dry_error<1e-5
r=dict(result='REFINEMENT_TOPOLOGY_AND_DRY_SURFACE_PASS',original_boundary_edges=int((oldcounts==1).sum()),new_boundary_segments=int((counts==1).sum()),nonmanifold_edge_counts_match_original_parent_edges=True,new_unmatched_edges=0,refined_triangles=len(refined),minimum_refined_double_area_m2=float(area.min()),maximum_dry_surface_refinement_error_m=dry_error,central_abs_x_11m_exact=bool(np.array_equal(v[np.abs(before[:,0])<=11],before[np.abs(before[:,0])<=11])),scope='Full mesh edge-valence audit and refined dry-surface coplanarity; not Unreal collision, actual flight or visual acceptance.',whole_goal_accepted=False)
r['proposal_sha256']=hashlib.sha256((H/'proposal-closed.npz').read_bytes()).hexdigest()
(H/'topology-proof.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
