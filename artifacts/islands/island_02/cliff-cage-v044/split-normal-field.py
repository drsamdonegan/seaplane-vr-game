"""Angle-weighted normal fans, coupled across the two exact shared wall boundaries."""
from pathlib import Path
import numpy as np,json
H=Path(__file__).parent;S=H.with_name('cliff-cage-v043')
def compute(degrees):
 rows=[];vertices=[];faces=[];selected=[];offset=0
 for sector in ('04','05'):
  name='SM_Island02_Sector_'+sector;d=np.load(S/(name+'.npz'));v=d['blender_vertices_m'];f=d['triangles'];cap=int(d['common_cap_face_count']);back=d['refinement42_backing_vertices'];moved=np.zeros(len(v),bool);moved[:len(back)]=np.any(v[:len(back)]!=back,axis=1);mask=np.any(moved[f],axis=1);mask[-cap:]=False
  rows.append(dict(name=name,v=v,f=f,selected=mask,old_normals=d['corner_normals_blender'],exterior_faces=len(f)-cap));vertices.append(v);faces.append(f[:-cap]+offset);selected.append(mask[:-cap]);offset+=len(v)
 # This coordinate weld is used for normal adjacency only, never mesh topology.
 v,remap=np.unique(np.concatenate(vertices),axis=0,return_inverse=True);f=remap[np.concatenate(faces)];selected=np.concatenate(selected);xyz=v[f].astype(float);cross=np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]);length=np.linalg.norm(cross,axis=1);assert (length>0).all();norm=cross/length[:,None]
 raw=np.stack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]],axis=1).reshape(-1,2);edges,inv,count=np.unique(np.sort(raw,axis=1),axis=0,return_inverse=True,return_counts=True);order=np.argsort(inv,kind='stable');starts=np.r_[0,np.cumsum(count)[:-1]];valid=np.flatnonzero(count==2);a=order[starts[valid]];b=order[starts[valid]+1];fa=a//3;fb=b//3
 both=selected[fa]&selected[fb];angles=np.einsum('ij,ij->i',norm[fa],norm[fb]);join=both&(angles>=np.cos(np.radians(degrees)));a=a[join];b=b[join];fa=fa[join];fb=fb[join]
 # Each corner has one label. Union only across a shared edge below the
 # selected crease threshold, keeping disconnected vertex fans separate.
 parent=np.arange(len(f)*3,dtype=np.int32)
 def root(i):
  while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
  return i
 for edge_a,edge_b,face_a,face_b in zip(a,b,fa,fb):
  for endpoint in range(2):
   ca=int(edge_a%3+endpoint)%3;vertex=int(f[face_a,ca]);cb=int(np.flatnonzero(f[face_b]==vertex)[0]);u=root(int(face_a*3+ca));w=root(int(face_b*3+cb))
   if u!=w:parent[max(u,w)]=min(u,w)
 while True:
  compressed=parent[parent]
  if np.array_equal(parent,compressed):break
  parent=compressed
 weights=[]
 for corner in range(3):
  e=xyz[:,(corner+1)%3]-xyz[:,corner];g=xyz[:,(corner+2)%3]-xyz[:,corner];weights.append(np.arctan2(np.linalg.norm(np.cross(e,g),axis=1),np.einsum('ij,ij->i',e,g)))
 weights=np.stack(weights,axis=1);assert np.all(weights>0);accum=np.zeros((len(parent),3),float);np.add.at(accum,parent,(weights[:,:,None]*norm[:,None,:]).reshape(-1,3));wanted=accum[parent];wanted/=np.linalg.norm(wanted,axis=1)[:,None];wanted=wanted.reshape(-1,3,3).astype(np.float32)
 start=0;results=[]
 for row in rows:
  n=row['exterior_faces'];target=row['old_normals'].copy();mask=row['selected'][:n];target[:n][mask]=wanted[start:start+n][mask];ids=np.flatnonzero(row['selected']);deviation=np.degrees(np.arccos(np.clip(np.einsum('ijk,ik->ij',target[ids].astype(float),norm[start:start+n][ids]),-1,1)));results.append(dict(name=row['name'],target=target,selected_faces=ids,maximum_smoothing_deviation_degrees=float(deviation.max())));start+=n
 proof=dict(angle_degrees=degrees,weighting='corner-angle',geometry_unchanged=True,selected_faces=int(selected.sum()),smoothed_shared_edges=len(a),retained_sharp_edges=int((both&~join).sum()),ambiguous_coordinate_edges_not_smoothed=int((count!=2).sum()),common_wall_boundary_coupled=True)
 return results,proof
