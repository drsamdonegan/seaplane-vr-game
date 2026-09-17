"""Angle weighted normal fans with an explicit25-degree final deviation bound."""
import numpy as np
def compute(v,f,limit=25.0,edge_limit=35.0):
 xyz=v[f].astype(float);cross=np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]);normals=cross/np.linalg.norm(cross,axis=1)[:,None];weights=[]
 for c in range(3):
  a=xyz[:,(c+1)%3]-xyz[:,c];b=xyz[:,(c+2)%3]-xyz[:,c];weights.append(np.arctan2(np.linalg.norm(np.cross(a,b),axis=1),np.einsum('ij,ij->i',a,b)))
 weights=np.stack(weights,axis=1).ravel();corners=np.repeat(normals,3,axis=0);result=corners.copy();flat=f.ravel();order=np.argsort(flat,kind='stable');starts=np.r_[0,np.flatnonzero(np.diff(flat[order]))+1,len(flat)];threshold=np.cos(np.radians(limit));edge_threshold=np.cos(np.radians(edge_limit));merged=0
 for lo,hi in zip(starts[:-1],starts[1:]):
  ids=order[lo:hi];faces=ids//3;n=corners[ids];w=weights[ids];parent=np.arange(len(ids));members={i:[i] for i in range(len(ids))};pairs=[]
  for i in range(len(ids)):
   for j in range(i+1,len(ids)):
    dot=n[i]@n[j]
    if dot>=edge_threshold and len(set(f[faces[i]])&set(f[faces[j]]))==2:pairs.append((-dot,i,j))
  def root(i):
   while parent[i]!=i:i=parent[i]
   return i
  for _,a,b in sorted(pairs):
   a=root(a);b=root(b)
   if a==b:continue
   union=members[a]+members[b];normal=(n[union]*w[union,None]).sum(0);normal/=np.linalg.norm(normal)
   if np.all(n[union]@normal>=threshold-1e-12):parent[b]=a;members[a]=union;del members[b];merged+=1
  for group in members.values():
   normal=(n[group]*w[group,None]).sum(0);normal/=np.linalg.norm(normal);result[ids[group]]=normal
 errors=np.degrees(np.arccos(np.clip(np.einsum('ij,ij->i',result,corners),-1,1)));assert errors.max()<=limit+1e-7
 return result.reshape(-1,3,3),dict(method='edge-connected corner-angle fans with final deviation bound',limit_degrees=limit,edge_limit_degrees=edge_limit,merged_corner_pairs=merged,maximum_face_deviation_degrees=float(errors.max()))
