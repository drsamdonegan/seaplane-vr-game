"""Conforming source-data refinement and layered relief; Blender source remains unchanged here."""
from pathlib import Path
import numpy as np,json,hashlib
H=Path(__file__).parent;S=H.with_name('shoreline-form-v001')
def smooth(t):
 t=np.clip(t,0,1);return t*t*(3-2*t)
def run():
 assert not (H/'refinement.npz').exists()
 cfg=json.loads((H/'relief-config.json').read_text());raw=np.load(S/'terrain-before.npz');old=np.load(S/'proposal.npz')['vertices'];faces=raw['faces'].copy();v=old.astype(np.float64)*[1,-1,1];parent=np.arange(len(faces),dtype=np.int32);bary={};history=[];original_count=len(faces)
 def noise(y,z,salt):
  iy=np.floor(y);iz=np.floor(z);fy=y-iy;fz=z-iz
  def h(a,b):
   value=np.sin(a*127.1+b*311.7+salt*74.7)*43758.5453123;return value-np.floor(value)
  return ((1-fy)*h(iy,iz)+fy*h(iy+1,iz))*(1-fz)+((1-fy)*h(iy,iz+1)+fy*h(iy+1,iz+1))*fz
 def weight(vv):
  x,y,z=vv.T;side=smooth((np.abs(x)-cfg['central_half_width_m'])/cfg['inner_x_fade_m'])*(1-smooth((np.abs(x)-cfg['outer_x_start_m'])/cfg['outer_x_fade_m']))
  along=smooth((y-cfg['region_y_m'][0])/cfg['along_fade_m'][0])*(1-smooth((y-(cfg['region_y_m'][1]-cfg['along_fade_m'][1]))/cfg['along_fade_m'][1]))
  depth=smooth((-z+cfg['dry_z_m'])/cfg['upper_depth_fade_m'])*(1-smooth((-z-cfg['deep_start_m'])/cfg['deep_fade_m']))
  geology=np.zeros_like(y)
  for i,(ys,zs,amount) in enumerate(cfg['noise_scales']):geology+=amount*noise(y/ys,(z+.18*np.sin(y*.29+np.sign(x)))/zs,cfg['noise_salt']+i*19+np.sign(x)*3)
  return side*along*depth*(.10+.90*geology)
 def refine(plane=None):
  nonlocal v,faces,parent,bary
  t=v[faces];lo=t.min(1);hi=t.max(1);region=(lo[:,0]<48)&(hi[:,0]>-48)&(lo[:,1]<113)&(hi[:,1]>66)&(lo[:,2]<-.8)&(hi[:,2]>-12)
  active=np.flatnonzero(region);edges=np.concatenate([faces[active][:,[0,1]],faces[active][:,[1,2]],faces[active][:,[2,0]]]);edges=np.unique(np.sort(edges,axis=1),axis=0);a=v[edges[:,0]];b=v[edges[:,1]]
  if plane is not None:
   pick=((a[:,2]<plane-1e-6)&(b[:,2]>plane+1e-6))|((b[:,2]<plane-1e-6)&(a[:,2]>plane+1e-6));edges=edges[pick];a=a[pick];b=b[pick];fraction=(plane-a[:,2])/(b[:,2]-a[:,2])
  else:
   mid=(a+b)*.5;pick=(np.linalg.norm(a-b,axis=1)>cfg['refine_edge_m'])&(np.maximum(a[:,2],b[:,2])<=-.799999)&(weight(mid)>0);edges=edges[pick];a=a[pick];b=b[pick];fraction=np.full(len(edges),.5)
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
 for plane in cfg['planes_m']:refine(plane)
 for i in range(cfg['max_refinement_passes']):
  if refine()==0:break
 ids=np.asarray(sorted(bary),np.int32);bb=np.asarray([bary[int(i)] for i in ids],np.float64);original=(old*[1,-1,1])[raw['faces'][parent[ids]]];reconstructed=np.einsum('ijk,ikl->ijl',bb,original);error=float(np.max(np.abs(reconstructed-v[faces[ids]])));assert error<1e-8,error
 w=weight(v);assert np.max(v[faces[np.any(w[faces]>0,axis=1)],2])<=-.799999
 np.savez_compressed(H/'refinement.npz',before=v,faces=faces,parent=parent,refined_faces=ids,barycentric=bb,weights=w)
 record=dict(result='ARCH_RELIEF_COPLANAR_REFINEMENT',original_triangles=original_count,triangles=len(faces),vertices=len(v),new_vertices=len(v)-len(old),refined_faces=len(ids),free_vertices=int(np.count_nonzero(w)),maximum_barycentric_error_m=error,history=history,source_changed=False)
 (H/'refinement.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record));return record
if __name__=='__main__':run()
