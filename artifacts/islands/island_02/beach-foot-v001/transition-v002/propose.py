"""Surface-distance feather on the adjacent dry sand; geometry remains unchanged."""
from pathlib import Path
import numpy as np,json,heapq,hashlib
H=Path(__file__).parent;P=H.parent;d=np.load(P/'native-expectations.npz');v=d['vertices_cm']/100;f=d['triangles'];mat=d['material_indices'];foot=np.array(json.loads((P/'contact-proposal.json').read_text())['changed_face_ids'],np.int32);assert np.all(mat[foot]==0)
centres=v[f].mean(1);sand=(mat==1)&(centres[:,0]>-70)&(centres[:,0]<70)&(centres[:,1]>195)&(centres[:,1]<260)&(centres[:,2]>.6)&(centres[:,2]<4.2);ids=np.flatnonzero(sand)
foot_vertices=np.unique(f[foot]);sand_vertices=np.unique(f[ids]);seeds=np.intersect1d(foot_vertices,sand_vertices);adj={int(i):{} for i in sand_vertices}
for a,b,c in f[ids]:
 for u,w in [(a,b),(b,c),(c,a)]:
  dist=float(np.linalg.norm(v[u]-v[w]));adj[int(u)][int(w)]=dist;adj[int(w)][int(u)]=dist
width=1.25;distances={int(i):0. for i in seeds};heap=[(0.,int(i)) for i in seeds];heapq.heapify(heap)
while heap:
 value,i=heapq.heappop(heap)
 if value!=distances[i] or value>=width:continue
 for j,length in adj[i].items():
  next_value=value+length
  if next_value<distances.get(j,float('inf')) and next_value<width:distances[j]=next_value;heapq.heappush(heap,(next_value,j))
weight=np.zeros(len(v),np.float32);weight[foot_vertices]=1
for i,value in distances.items():
 t=max(0.,1-value/width);weight[i]=t*t*(3-2*t)
band=ids[np.any(weight[f[ids]]>0,axis=1)];selected=np.sort(np.concatenate([foot,band]));assert len(np.unique(selected))==len(selected)
# Outer sand boundaries reach exactly zero; original cliff boundaries remain exactly one.
np.savez_compressed(H/'contact-mask.npz',face_ids=selected,foot_faces=foot,sand_band_faces=band,vertex_weights=weight)
points=v[f[selected]];area=np.linalg.norm(np.cross(points[:,1]-points[:,0],points[:,2]-points[:,0]),axis=1).sum()/2
r=dict(result='BEACH_FOOT2_BLEND_MASK_PROPOSED',foot_faces=len(foot),sand_band_faces=len(band),total_faces=len(selected),area_m2=float(area),width_m=width,seed_vertices=len(seeds),intermediate_weight_vertices=int(((weight>0)&(weight<1)).sum()),bounds_local_m=[points.min((0,1)).tolist(),points.max((0,1)).tolist()],mask_sha256=hashlib.sha256((H/'contact-mask.npz').read_bytes()).hexdigest(),scope='Vertex red only on isolated contact section; preserve source alpha, geometry, normals, UVs and other objects.')
(H/'contact-proposal.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
