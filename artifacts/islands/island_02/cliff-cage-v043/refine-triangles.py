"""Conforming midpoint refinement: each shared edge gets exactly one new vertex."""
import numpy as np

def run(vertices,triangles,wall,cap,spec):
 v=vertices.copy();f=triangles.copy();pid=np.arange(len(f),dtype=np.int32);rounds=[]
 for iteration in range(spec['rounds']):
  xyz=v[f].astype(float);e=xyz[:,[1,2,0]]-xyz;edge2=np.einsum('ijk,ijk->ij',e,e);area=np.linalg.norm(np.cross(e[:,0],-e[:,2]),axis=1)*.5
  bad=cap[pid]|(area<=spec['min_incident_face_area_m2'])|(area/np.maximum(edge2.max(1),1e-30)<=spec['min_incident_face_area_ratio'])
  in_bounds=np.any((166 < -xyz[:,:,1])&(-xyz[:,:,1]<219)&(3 < xyz[:,:,2])&(xyz[:,:,2]<42),axis=1);active_faces=wall[pid]&in_bounds
  raw=np.stack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]],axis=1);edges,inverse=np.unique(np.sort(raw.reshape(-1,2),axis=1),axis=0,return_inverse=True);emap=inverse.reshape(-1,3)
  wanted=np.zeros(len(edges),bool);wanted[emap[active_faces].ravel()]=True;wanted&=np.linalg.norm(v[edges[:,1]].astype(float)-v[edges[:,0]],axis=1)>spec['target_edge_m'];count=int(wanted.sum());blocked=np.zeros(len(edges),bool);blocked[emap[bad].ravel()]=True;wanted&=~blocked;selected=np.flatnonzero(wanted)
  rounds.append(dict(iteration=iteration,candidates=count,refined_edges=len(selected),protected_or_slender_edges=count-len(selected)))
  if not len(selected):break
  ids=np.full(len(edges),-1,np.int32);ids[selected]=np.arange(len(v),len(v)+len(selected));midpoints=((v[edges[selected,0]].astype(float)+v[edges[selected,1]])*.5).astype(np.float32);v=np.concatenate([v,midpoints]);mid=ids[emap];code=(mid>=0)@np.array([1,2,4]);out=[];parents=[]
  for bits in range(8):
   ii=np.flatnonzero(code==bits)
   if not len(ii):continue
   face=f[ii];m=mid[ii]
   if bits==0:sub=face[:,None,:]
   elif bits in (1,2,4):
    shift={1:0,2:1,4:2}[bits];face=np.roll(face,-shift,axis=1);m=np.roll(m,-shift,axis=1);a,b,c=face.T;p=m[:,0];sub=np.stack([np.c_[a,p,c],np.c_[p,b,c]],axis=1)
   elif bits in (3,5,6):
    # Rotate so the selected edges meet at a. Split the remaining quadrilateral
    # along its shorter diagonal; both choices retain the original winding.
    shift={3:1,5:0,6:2}[bits];face=np.roll(face,-shift,axis=1);m=np.roll(m,-shift,axis=1);a,b,c=face.T;p=m[:,0];r=m[:,2];assert np.all(p>=0)&np.all(r>=0)
    choice=np.linalg.norm(v[p].astype(float)-v[c],axis=1)<=np.linalg.norm(v[b].astype(float)-v[r],axis=1)
    second=np.where(choice[:,None],np.c_[p,b,c],np.c_[p,b,r]);third=np.where(choice[:,None],np.c_[p,c,r],np.c_[b,c,r]);sub=np.stack([np.c_[a,p,r],second,third],axis=1)
   else:
    a,b,c=face.T;p,q,r=m.T;sub=np.stack([np.c_[a,p,r],np.c_[p,b,q],np.c_[r,q,c],np.c_[p,q,r]],axis=1)
   out.append(sub.reshape(-1,3));parents.append(np.repeat(pid[ii],sub.shape[1]))
  f=np.concatenate(out).astype(np.int32);pid=np.concatenate(parents)
 order=np.argsort(pid,kind='stable');f=f[order];pid=pid[order]
 # This checks the real refined asset, including all mixed one/two/three-edge
 # cases and transitions to protected triangles, before any displacement.
 directed=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);ed,ix,count=np.unique(np.sort(directed,axis=1),axis=0,return_inverse=True,return_counts=True);sign=np.zeros(len(ed),int);np.add.at(sign,ix,np.where(directed[:,0]<directed[:,1],1,-1));assert np.all(count==2) and not sign.any()
 assert np.array_equal(v[:len(vertices)],vertices)
 return v,f,pid,rounds
