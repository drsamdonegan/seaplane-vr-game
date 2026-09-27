from pathlib import Path
from collections import Counter
import json,numpy as np,hashlib
H=Path(__file__).parent;a=dict(np.load(H/'original-far.npz'));ix=np.where(a['material_indices']==2)[0];xyz=a['vertices_cm'][a['faces'][ix]]
vertices,inverse=np.unique(xyz.reshape(-1,3),axis=0,return_inverse=True);faces=inverse.reshape(-1,3);parent=np.arange(len(vertices))
def root(i):
    while parent[i]!=i:parent[i]=parent[parent[i]];i=int(parent[i])
    return i
for tri in faces:
    for v in tri[1:]:parent[root(int(v))]=root(int(tri[0]))
groups={}
for i,face in zip(ix,faces):groups.setdefault(root(int(face[0])),[]).append(int(i))
rows=[]
for k,indices in groups.items():
    mask=np.isin(ix,indices);fs=faces[mask];ids=np.unique(fs);pts=vertices[ids];edges=Counter(tuple(sorted((int(f[i]),int(f[(i+1)%3])))) for f in fs for i in range(3))
    rows.append(dict(id=k,source_face_indices=indices,triangles=len(indices),vertices=len(ids),boundary_edges=sum(v==1 for v in edges.values()),nonmanifold_edges=sum(v>2 for v in edges.values()),bounds_m=[pts.min(0).tolist(),pts.max(0).tolist()]))
np.savez_compressed(H/'welded-branches.npz',vertices=vertices,faces=faces,source_face_indices=ix)
(H/'welded-components.json').write_text(json.dumps(rows,indent=2)+'\n')
r=dict(result='EXACT_POSITION_WELDED_TOPOLOGY_INSPECTED',source_sha256=hashlib.sha256((H/'original-far.npz').read_bytes()).hexdigest(),triangles=len(faces),corner_vertices=len(xyz)*3,unique_positions=len(vertices),components=len(rows),component_triangle_counts=sorted([x['triangles'] for x in rows]),boundary_edges=sum(x['boundary_edges'] for x in rows),nonmanifold_edges=sum(x['nonmanifold_edges'] for x in rows),scope='Read-only exact-position connectivity, original face/corner attributes remain unchanged.')
(H/'topology-summary.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k!='component_triangle_counts'}));print('component sizes',dict(Counter(r['component_triangle_counts'])))
