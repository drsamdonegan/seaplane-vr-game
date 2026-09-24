"""Conforming underwater passage slope over the full visible support, preserving dry cliffs; data proposal, not an engine mutation."""
from pathlib import Path
import numpy as np,json,hashlib
H=Path(__file__).parent;S=H.with_name('shoreline-form-v001')
def smooth(t):
 t=np.clip(t,0,1);return t*t*(3-2*t)
def run():
 assert not (H/'proposal-closed.npz').exists()
 raw=np.load(S/'terrain-before.npz');old=np.load(S/'proposal.npz')['vertices'];faces=raw['faces'].copy();v=old.astype(np.float64)*[1,-1,1];parent=np.arange(len(faces),dtype=np.int32);bary={};history=[];original_count=len(faces)
 def weight(vv):
  x,y,z=vv.T
  side=smooth((np.abs(x)-11)/3)*(1-smooth((np.abs(x)-26)/34))
  along=smooth((y-5)/18)*(1-smooth((y-108)/24))
  depth=smooth((-z-.8)/5.2)*(1-smooth((-z-22)/15))
  return side*along*depth*(.82+.18*np.sin(y*.11+np.sign(x)))
 def refine(plane=None):
  nonlocal v,faces,parent,bary
  t=v[faces];lo=t.min(1);hi=t.max(1);region=(lo[:,0]<60)&(hi[:,0]>-60)&(lo[:,1]<132)&(hi[:,1]>5)&(lo[:,2]<-.8)&(hi[:,2]>-37)
  active=np.flatnonzero(region);edges=np.concatenate([faces[active][:,[0,1]],faces[active][:,[1,2]],faces[active][:,[2,0]]]);edges=np.unique(np.sort(edges,axis=1),axis=0);a=v[edges[:,0]];b=v[edges[:,1]]
  if plane is not None:
   pick=((a[:,2]<plane-1e-6)&(b[:,2]>plane+1e-6))|((b[:,2]<plane-1e-6)&(a[:,2]>plane+1e-6));edges=edges[pick];a=a[pick];b=b[pick];fraction=(plane-a[:,2])/(b[:,2]-a[:,2])
  else:
   mid=(a+b)*.5;pick=(np.linalg.norm(a-b,axis=1)>1.0)&(np.maximum(a[:,2],b[:,2])<=-.799999)&(weight(mid)>0);edges=edges[pick];a=a[pick];b=b[pick];fraction=np.full(len(edges),.5)
  if not len(edges):return 0
  points=a+(b-a)*fraction[:,None]
  if plane is not None:points[:,2]=plane
  count=len(v);scale=np.int64(count+len(edges)+1);keys=edges[:,0].astype(np.int64)*scale+edges[:,1];mapping={int(k):(count+i,float(fraction[i])) for i,k in enumerate(keys)}
  allkeys=np.minimum(faces,np.roll(faces,-1,axis=1)).astype(np.int64)*scale+np.maximum(faces,np.roll(faces,-1,axis=1));affected=np.flatnonzero(np.isin(allkeys,keys).any(1));verts=list(points);newf=[];newp=[];newb=[]
  for fi in affected:
   tri=faces[fi];bb=bary.get(int(fi),np.eye(3));poly=[];pb=[]
   for j in range(3):
    k=(j+1)%3;poly.append(int(tri[j]));pb.append(bb[j]);key=int(allkeys[fi,j])
    if key in mapping:
     vi,frac=mapping[key];frac=frac if tri[j]<tri[k] else 1-frac;poly.append(vi);pb.append(bb[j]*(1-frac)+bb[k]*frac)
   coords=np.asarray([v[vi] if vi<count else points[vi-count] for vi in poly]);groups=[list(range(len(poly)))]
   if plane is not None and np.sum(np.abs(coords[:,2]-plane)<1e-8)>=2:
    # Connect the two cut points explicitly. A centroid fan would create new
    # triangles crossing the protected plane and is therefore invalid here.
    groups=[[j for j in range(len(poly)) if coords[j,2]>=plane-1e-8],[j for j in range(len(poly)) if coords[j,2]<=plane+1e-8]]
   def triangulate(group):
    if len(group)<3:return float('inf'),[]
    best=(-1,[])
    for k in range(1,len(group)-1):
     ii=[group[0],group[k],group[-1]];qq=coords[ii];area2=np.linalg.norm(np.cross(qq[1]-qq[0],qq[2]-qq[0]));lengths=((qq-np.roll(qq,1,axis=0))**2).sum();quality=area2/max(lengths,1e-30)
     if quality<1e-14:continue
     ql,left=triangulate(group[:k+1]);qr,right=triangulate(group[k:]);score=min(quality,ql,qr)
     if score>best[0]:best=(score,[ii]+left+right)
    return best
   ids=[]
   for group in groups:
    quality,ii=triangulate(group);assert quality>0,(int(fi),plane,coords.tolist(),group);ids.extend(ii)
   for inds in ids:newf.append([poly[j] for j in inds]);newp.append(parent[fi]);newb.append([pb[j] for j in inds])
  keep=np.ones(len(faces),bool);keep[affected]=False;oldids=np.flatnonzero(keep);remap=np.full(len(faces),-1,np.int32);remap[oldids]=np.arange(len(oldids));bary={int(remap[k]):val for k,val in bary.items() if keep[k]};offset=len(oldids)
  bary.update({offset+i:np.asarray(val) for i,val in enumerate(newb)});faces=np.concatenate([faces[keep],np.asarray(newf,np.int32)]);parent=np.concatenate([parent[keep],np.asarray(newp,np.int32)]);v=np.concatenate([v,np.asarray(verts)])
  history.append(dict(plane=plane,edges=len(edges),affected_faces=len(affected),triangles=len(faces)));return len(edges)
 for plane in [-.8,-2.5,-6.,-12.,-22.,-30.,-37.]:refine(plane)
 for i in range(7):
  if refine()==0:break
 before=v.copy();w=weight(v);full_delta=np.column_stack([np.sign(v[:,0])*8*w,np.zeros(len(v)),np.zeros(len(v))]);affected=np.flatnonzero(np.any(w[faces]>0,axis=1));a=before[faces[affected]];assert a[:,:,2].max()<=-.799999;na=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);area=np.linalg.norm(na,axis=1);trials=[]
 for scale in [1.,.75,.5,.25]:
  delta=full_delta*scale;v=before+delta;b=v[faces[affected]];nb=np.cross(b[:,1]-b[:,0],b[:,2]-b[:,0]);bad=affected[(area>1e-10)&((na*nb).sum(1)<=0)];trials.append(dict(scale=scale,reversals=len(bad),first_faces=bad[:20].tolist()))
  if not len(bad):break
 (H/'amplitude-trials.json').write_text(json.dumps(trials,indent=2)+'\n')
 # This deformation moves the inner corner into the solid, away from the channel.
 assert np.array_equal(v[w==0],before[w==0]);assert np.array_equal(v[:,2],before[:,2]);assert np.array_equal(v[before[:,2]>=-.8],before[before[:,2]>=-.8])
 affected=np.flatnonzero(np.any(w[faces]>0,axis=1));a=before[faces[affected]];b=v[faces[affected]];na=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);nb=np.cross(b[:,1]-b[:,0],b[:,2]-b[:,0]);dot=(na*nb).sum(1);area=np.linalg.norm(na,axis=1);bad=affected[(area>1e-10)&(dot<=0)]
 if len(bad):
  np.savez_compressed(H/'rejected-refinement.npz',before=before,faces=faces,parent=parent,refined_faces=np.asarray(sorted(bary),np.int32),barycentric=np.asarray([bary[i] for i in sorted(bary)]),weights=w)
  examples=[]
  for index in bad[:5]:
   aa=before[faces[index]];bbv=v[faces[index]];nn=np.cross(aa[1]-aa[0],aa[2]-aa[0]);mm=np.cross(bbv[1]-bbv[0],bbv[2]-bbv[0]);examples.append(dict(face=int(index),parent=int(parent[index]),before=aa.tolist(),after=bbv.tolist(),area2=float(np.linalg.norm(nn)),new_area2=float(np.linalg.norm(mm)),normal_dot=float(nn@mm)))
  (H/'rejected-refinement.json').write_text(json.dumps(dict(trials=trials,examples=examples,history=history),indent=2)+'\n')
 assert not len(bad),('Face orientation reversal',bad[:20].tolist())
 assert np.all(np.abs(v[w>0,0])>=np.abs(before[w>0,0])) and np.min(np.abs(v[w>0,0]))>2
 ids=np.asarray(sorted(bary),np.int32);bb=np.asarray([bary[int(i)] for i in ids],np.float64);orig=(old*[1,-1,1])[raw['faces'][parent[ids]]];reconstructed=np.einsum('ijk,ikl->ijl',bb,orig);max_error=float(np.max(np.abs(reconstructed-before[faces[ids]])));assert max_error<1e-8,max_error
 assert np.array_equal(v[np.abs(before[:,0])<=11],before[np.abs(before[:,0])<=11])
 np.savez_compressed(H/'proposal-closed.npz',vertices=(v*[1,-1,1]).astype(np.float32),before=(before*[1,-1,1]).astype(np.float32),faces=faces,parent=parent,refined_faces=ids,barycentric=bb,affected_faces=affected,weights=w)
 depth=[]
 for lo,hi in [(-2.5,-.8),(-6,-2.5),(-10,-6),(-22,-10),(-37,-22)]:
  mask=(before[:,2]>=lo)&(before[:,2]<hi)&(w>0);depth.append(dict(depth_interval_m=[lo,hi],vertices=int(mask.sum()),max_recess_m=float(np.linalg.norm(delta[mask],axis=1).max()) if mask.any() else 0))
 with (H/'proposal-closed.npz').open('rb') as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
 r=dict(result='SUBMERGED_PASSAGE_SLOPE_PROPOSAL',proposal_sha256=digest,old_triangles=original_count,new_triangles=len(faces),new_vertices=len(v)-len(old),refined_faces=len(ids),affected_faces=len(affected),amplitude_scale=scale,amplitude_trials=trials,no_orientation_reversals=True,unmoved_dry_surface=True,maximum_coplanar_refinement_error_m=max_error,depth_intervals=depth,history=history,scope='Data proposal only. Added topology at submerged depths permits shallow recess; z and all surface positions above -0.8m remain fixed. New slope normals/UVs require source authoring and native review.',whole_goal_accepted=False)
 r['central_abs_x_11m_exact']=True
 (H/'proposal-closed.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r));return r
if __name__=='__main__':run()
