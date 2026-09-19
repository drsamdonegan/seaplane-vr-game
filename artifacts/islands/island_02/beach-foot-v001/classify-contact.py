"""Read-only connected dry sand-wall classification on the current source topology."""
from pathlib import Path
import numpy as np,json,hashlib
H=Path(__file__).parent;d=np.load(H.with_name('shore-finish-v001')/'native-expectations.npz');v=d['vertices_cm']/100;f=d['triangles'];mat=d['material_indices'];p=v[f];centre=p.mean(1);cross=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);length=np.linalg.norm(cross,axis=1);nz=-cross[:,2]/np.maximum(length,1e-12)
# Y reflection reverses winding; native upward-facing beach must be positive.
assert np.median(nz[(mat==1)&(centre[:,2]>0)&(centre[:,2]<1)])>.7
eligible=(mat==1)&(centre[:,0]>-70)&(centre[:,0]<70)&(centre[:,1]>195)&(centre[:,1]<260)&(centre[:,2]>.8)&(centre[:,2]<4.2)&(nz<.70)
ids=np.flatnonzero(eligible);rock_vertices=np.zeros(len(v),bool);rock_vertices[np.unique(f[mat==0])]=True
edges={};adj={int(i):set() for i in ids};seeds=[]
for i in ids:
 t=f[i]
 if rock_vertices[t].sum()>=2:seeds.append(int(i))
 for a,b in zip(t,np.roll(t,-1)):
  key=tuple(sorted((int(a),int(b))))
  if key in edges:adj[int(i)].add(edges[key]);adj[edges[key]].add(int(i))
  else:edges[key]=int(i)
visited=set(seeds);todo=seeds.copy()
while todo:
 for i in adj[todo.pop()]:
  if i not in visited:visited.add(i);todo.append(i)
chosen=np.array(sorted(visited),np.int32);assert len(chosen)>0
r=dict(result='BEACH_FOOT1_SOURCE_CONTACT_CLASSIFICATION',changed_face_ids=chosen.tolist(),eligible_faces=len(ids),seed_faces=len(seeds),chosen_faces=len(chosen),area_m2=float(length[chosen].sum()/2),bounds_local_m=[p[chosen].min((0,1)).tolist(),p[chosen].max((0,1)).tolist()],normal_z_quantiles=np.quantile(nz[chosen],[0,.1,.5,.9,1]).tolist(),recipe=dict(material_from=1,material_to=0,centroid_bounds_m=[[-70,195,.8],[70,260,4.2]],maximum_face_normal_z=.7,rule='Edge-connected steep dry sand faces seeded by at least two shared rock vertices; selected source faces only.'),source_geometry='shore-finish-v001/native-expectations.npz',scope='Material reassignment proposal. No vertices, normals, UVs, collision or cliff material edits. Native visual review required.')
(H/'contact-proposal.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k!='changed_face_ids'}))
