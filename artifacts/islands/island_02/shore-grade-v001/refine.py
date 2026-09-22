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
 chosen=np.isin(mat,[1,3])&(n[:,2]>0)&(abs(t[:,:,0]).max(1)<75)&(-t[:,:,1].min(1)<247)&(-t[:,:,1].max(1)>160)
 source_faces=np.flatnonzero(chosen);original_faces=f[chosen];global_ids=np.unique(original_faces);index=np.full(len(v),-1,np.int32);index[global_ids]=np.arange(len(global_ids))
 pos=v[global_ids].astype(float).tolist();faces=index[original_faces];parents=source_faces.copy();bary=np.tile(np.eye(3),(len(faces),1,1))
 es=np.sort(np.concatenate([faces[:,[0,1]],faces[:,[1,2]],faces[:,[2,0]]]),axis=1);unique,count=np.unique(es,axis=0,return_counts=True);assert count.max()==2
 boundary_edges=unique[count==1];boundary_vertices=np.unique(boundary_edges);boundary_keys={tuple(e) for e in boundary_edges};history=[]
 for iteration in range(16):
  a=np.asarray(pos);es=np.sort(np.concatenate([faces[:,[0,1]],faces[:,[1,2]],faces[:,[2,0]]]),axis=1);edges=np.unique(es,axis=0);mid=a[edges].mean(1);length=np.linalg.norm((a[edges[:,1]]-a[edges[:,0]])[:,:2],axis=1)
  eligible=(abs(a[:,0])<60)&(-a[:,1]>172)&(-a[:,1]<239)&(a[:,2]<-.1);eligible[boundary_vertices]=False
  select=(length>1.2)&eligible[edges].all(1)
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
 np.savez_compressed(H/'refined-input.npz',original_vertices=original,vertices=original,faces=faces,parents=parents,barycentric=bary,source_faces=source_faces,global_vertex_ids=global_ids,boundary_vertices=boundary_vertices)
 r=dict(result='BROAD_SEDIMENT_CONFORMING_REFINEMENT',pid=os.getpid(),source_faces=len(source_faces),refined_faces=len(faces),added_vertices=len(original)-len(global_ids),boundary_edges=len(boundary_edges),boundary_exact=True,parent_interpolation_error_m=float(np.max(np.abs(np.einsum('fij,fjk->fik',bary,v[f[parents]].astype(float))-ff))),history=history,source_unmodified=not bpy.data.is_dirty)
 (H/'refinement.json').write_text(json.dumps(r,indent=2)+'\n');return r
