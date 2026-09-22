"""Read visible sediment connectivity and folds before designing a new surface."""
from pathlib import Path
import bpy, numpy as np, json, os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent

def run():
 assert not bpy.data.is_dirty
 d=np.load(H/'terrain-before.npz');v=d['vertices'];f=d['faces'];mat=d['materials'];p=v[f];xy=p[:,:,:2]*[1,-1]
 sel=np.isin(mat,[1,3])&(xy[:,:,0].max(1)>-44)&(xy[:,:,0].min(1)<44)&(xy[:,:,1].max(1)>205)&(xy[:,:,1].min(1)<246)
 ids=np.flatnonzero(sel);ff=f[ids];vi=np.unique(ff);remap=np.full(len(v),-1,np.int32);remap[vi]=np.arange(len(vi));verts=v[vi];faces=remap[ff]
 pp=v[ff].astype(float);n=np.cross(pp[:,1]-pp[:,0],pp[:,2]-pp[:,0]);n/=np.maximum(np.linalg.norm(n,axis=1)[:,None],1e-20)
 edges=np.sort(np.concatenate([faces[:,[0,1]],faces[:,[1,2]],faces[:,[2,0]]]),axis=1);edge,inv,counts=np.unique(edges,axis=0,return_inverse=True,return_counts=True)
 tree=BVHTree.FromPolygons(verts.tolist(),faces.tolist(),all_triangles=True)
 xs=np.arange(-42,42.001,.5);ys=np.arange(205,246.001,.5);heights=np.full((len(ys),len(xs)),np.nan);hit_faces=np.full(heights.shape,-1,np.int32);normal_z=np.full_like(heights,np.nan);multi=np.zeros(heights.shape,np.uint8);second=np.full_like(heights,np.nan)
 for iy,y in enumerate(ys):
  for ix,x in enumerate(xs):
   origin=Vector((float(x),-float(y),8));co,nn,i,dist=tree.ray_cast(origin,Vector((0,0,-1)),30)
   if not co:continue
   heights[iy,ix]=co.z;normal_z[iy,ix]=nn.z;hit_faces[iy,ix]=ids[i];multi[iy,ix]=1
   co2,n2,i2,d2=tree.ray_cast(co-Vector((0,0,.001)),Vector((0,0,-1)),25)
   if co2:multi[iy,ix]=2;second[iy,ix]=co2.z
 parent=np.arange(len(vi))
 def find(x):
  while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
  return x
 for a,b in edge:parent[find(a)]=find(b)
 roots=np.array([find(i) for i in range(len(vi))]);labels,sz=np.unique(roots,return_counts=True)
 negative=ids[n[:,2]<=0]
 np.savez_compressed(H/'surface-survey.npz',vertex_ids=vi,vertices=verts,faces=faces,face_ids=ids,materials=mat[ids],normals=n,edges=edge,edge_incidence=counts,xs=xs,ys=ys,visible_height=heights,visible_face_ids=hit_faces,visible_normal_z=normal_z,vertical_hit_count=multi,second_height=second)
 rows=[]
 for i in negative:
  rows.append(dict(face=int(i),vertices=v[f[i]].tolist(),material=int(mat[i]),visible_samples=int((hit_faces==i).sum())))
 (H/'folded-faces.json').write_text(json.dumps(rows,indent=2)+'\n')
 r=dict(result='SEDIMENT_TOPOLOGY_SURVEY',pid=os.getpid(),source=bpy.data.filepath,patch_faces=len(ids),patch_vertices=len(vi),edge_incidence={str(int(k)):int((counts==k).sum()) for k in np.unique(counts)},connected_components=len(sz),component_sizes=sorted(sz.tolist(),reverse=True),downward_faces=len(negative),downward_faces_seen_from_above=int(np.isin(hit_faces,negative).sum()),rays=int(heights.size),surface_hits=int(np.isfinite(heights).sum()),multiple_surface_hits=int((multi>1).sum()),source_unmodified=not bpy.data.is_dirty,whole_goal_accepted=False)
 (H/'topology-review.json').write_text(json.dumps(r,indent=2)+'\n');return r
