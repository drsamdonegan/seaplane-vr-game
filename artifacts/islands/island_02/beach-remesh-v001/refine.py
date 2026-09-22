"""Conforming local refinement with exact parent-face coordinates; Blender MCP only."""
from pathlib import Path
import bpy,numpy as np,json,os,hashlib
from mathutils import Vector,kdtree
H=Path(__file__).parent

def run():
 assert not bpy.data.is_dirty
 d=np.load(H/'terrain-before.npz');v=d['vertices'];f=d['faces'];mat=d['materials']
 actual=np.empty(v.size,np.float32);bpy.data.objects['SM_Island02_Continuous69'].data.vertices.foreach_get('co',actual);assert np.array_equal(actual.reshape(-1,3),v)
 t=v[f].astype(float);n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);xy=t[:,:,:2]*[1,-1]
 chosen=np.isin(mat,[1,3])&(n[:,2]>0)&(xy[:,:,0].max(1)>-46)&(xy[:,:,0].min(1)<46)&(xy[:,:,1].max(1)>196)&(xy[:,:,1].min(1)<246)
 source_faces=np.flatnonzero(chosen);original_faces=f[chosen];global_ids=np.unique(original_faces);index=np.full(len(v),-1,np.int32);index[global_ids]=np.arange(len(global_ids))
 pos=v[global_ids].astype(float).tolist();faces=index[original_faces];parents=source_faces.copy();bary=np.tile(np.eye(3),(len(faces),1,1))
 es=np.sort(np.concatenate([faces[:,[0,1]],faces[:,[1,2]],faces[:,[2,0]]]),axis=1);unique,count=np.unique(es,axis=0,return_counts=True);assert count.max()==2
 boundary_edges=unique[count==1];boundary_vertices=np.unique(boundary_edges);boundary_keys={tuple(e) for e in boundary_edges};history=[]
 for iteration in range(16):
  a=np.asarray(pos);es=np.sort(np.concatenate([faces[:,[0,1]],faces[:,[1,2]],faces[:,[2,0]]]),axis=1);edges=np.unique(es,axis=0);mid=a[edges].mean(1);length=np.linalg.norm((a[edges[:,1]]-a[edges[:,0]])[:,:2],axis=1)
  select=(length>.65)&(abs(mid[:,0])<43)&(-mid[:,1]>198)&(-mid[:,1]<239)&(mid[:,2]<.15)
  selected=[tuple(e) for e in edges[select] if tuple(e) not in boundary_keys]
  if not selected:break
  mids={}
  for e in selected:mids[e]=len(pos);pos.append(((a[e[0]]+a[e[1]])*.5).tolist())
  out=[];weights=[];lineage=[]
  for tri,bc,parent in zip(faces,bary,parents):
   mids_for=[mids.get(tuple(sorted((tri[j],tri[(j+1)%3])))) for j in range(3)];cnt=sum(x is not None for x in mids_for)
   if not cnt:out.append(tri);weights.append(bc);lineage.append(parent);continue
   vertices=list(tri)+mids_for;values=list(bc)+[(bc[j]+bc[(j+1)%3])*.5 for j in range(3)]
   if cnt==3:patterns=[[0,3,5],[3,1,4],[5,4,2],[3,4,5]]
   elif cnt==1:
    j=next(j for j in range(3) if mids_for[j] is not None);patterns=[[j,3+j,(j+2)%3],[3+j,(j+1)%3,(j+2)%3]]
   else:
    # Rotate so split edges are AB and BC; triangulate the residual quad.
    j=next(j for j in range(3) if mids_for[j] is not None and mids_for[(j+1)%3] is not None);aa=j;bb=(j+1)%3;cc=(j+2)%3;ab=3+j;bcid=3+(j+1)%3
    patterns=[[bb,bcid,ab],[aa,ab,cc],[ab,bcid,cc]]
   for pattern in patterns:out.append([vertices[k] for k in pattern]);weights.append([values[k] for k in pattern]);lineage.append(parent)
  faces=np.asarray(out,np.int32);bary=np.asarray(weights,float);parents=np.asarray(lineage,np.int32);history.append(dict(iteration=iteration+1,split_edges=len(selected),vertices=len(pos),faces=len(faces)))
 assert not selected,('Refinement did not converge',history)
 original=np.asarray(pos,dtype=np.float32);ff=original[faces].astype(float);nn=np.cross(ff[:,1]-ff[:,0],ff[:,2]-ff[:,0]);assert np.all(nn[:,2]>0)
 assert np.max(np.abs(np.einsum('fij,fjk->fik',bary,v[f[parents]].astype(float))-ff))<2e-5
 # Verify conforming shared edges, preserving the exact source-patch boundary.
 es=np.sort(np.concatenate([faces[:,[0,1]],faces[:,[1,2]],faces[:,[2,0]]]),axis=1);eu,ec=np.unique(es,axis=0,return_counts=True);assert ec.max()==2 and {tuple(e) for e in eu[ec==1]}==boundary_keys
 x=original[:,0].astype(float);y=-original[:,1].astype(float);z=original[:,2].astype(float)
 def smooth(t):t=np.clip(t,0,1);return t*t*(3-2*t)
 anchors=json.loads((H.with_name('beach-continuity-v001')/'surface-anchors.json').read_text());shore=np.interp(x,anchors['x'],anchors['shoreline_y'])
 target=np.minimum(-.19*np.maximum(0,shore-y),-.02)
 ceiling=-3+4*smooth((abs(x)-15)/9)+4*smooth((y-219.5)/8)
 target=np.minimum(target,ceiling)
 weight=smooth((y-199)/9)*(1-smooth((abs(x)-33)/10))*smooth(-z/.5)
 # Preserve the exact visible source boundary and blend in plan space.
 kd=kdtree.KDTree(len(boundary_vertices))
 for j,i in enumerate(boundary_vertices):kd.insert(Vector((x[i],y[i],0)),j)
 kd.balance()
 for i in np.flatnonzero(weight>0):weight[i]*=float(smooth((kd.find(Vector((x[i],y[i],0)))[2]-.25)/3))
 root=(abs(x)<=3)&(y>=234);fixed=(y<=199)|(z>=0)|root;fixed[boundary_vertices]=True;weight[fixed]=0
 new=original.copy();new[:,2]=(z+weight*(target-z)).astype(np.float32)
 # Every face crossing the protected route stays geometrically identical.
 route_faces=(-original[faces,1]).min(1)<=199;fixed_route=np.unique(faces[route_faces]);new[fixed_route]=original[fixed_route]
 # Whole triangles intersecting the berth approach rectangle must lie below -3m.
 tx=x[faces];ty=y[faces];inside=(tx.min(1)<=14)&(tx.max(1)>=-14)&(ty.min(1)<=218.5)&(ty.max(1)>=199)
 safe_vertices=np.unique(faces[inside]);can_change=~fixed[safe_vertices]&~np.isin(safe_vertices,fixed_route)
 ids=safe_vertices[can_change];new[ids,2]=np.minimum(new[ids,2],-3.001)
 assert np.array_equal(new[fixed],original[fixed]) and np.array_equal(new[fixed_route],original[fixed_route])
 changed=np.flatnonzero(new[:,2]!=original[:,2]);assert len(changed)>1000
 np.savez_compressed(H/'patch-proposal.npz',original_vertices=original,vertices=new,faces=faces,parents=parents,barycentric=bary,source_faces=source_faces,global_vertex_ids=global_ids,boundary_vertices=boundary_vertices,changed_vertices=changed)
 (H/'raw-refined-proposal.npz').write_bytes((H/'patch-proposal.npz').read_bytes())
 result=dict(result='CONFORMING_REFINED_SEDIMENT_PROPOSAL',pid=os.getpid(),source_patch_faces=len(source_faces),refined_patch_faces=len(faces),source_patch_vertices=len(global_ids),refined_patch_vertices=len(new),added_vertices=len(new)-len(global_ids),changed_vertices=len(changed),maximum_raise_m=float((new[:,2]-original[:,2]).max()),maximum_lower_m=float((original[:,2]-new[:,2]).max()),boundary_edges=len(boundary_edges),boundary_geometry_exact=True,route_faces_through_y199_exact=True,shared_edges_conforming=True,parent_coordinates_max_error_m=float(np.max(np.abs(np.einsum('fij,fjk->fik',bary,v[f[parents]].astype(float))-ff))),history=history,source_unmodified=not bpy.data.is_dirty,proposal_sha256=hashlib.sha256((H/'patch-proposal.npz').read_bytes()).hexdigest(),whole_goal_accepted=False)
 (H/'proposal-review.json').write_text(json.dumps(result,indent=2)+'\n');return result
