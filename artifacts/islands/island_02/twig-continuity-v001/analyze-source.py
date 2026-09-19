from pathlib import Path
import json,numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
H=Path(__file__).parent
rows=[]
for lod in range(4):
 d=dict(np.load(H/('SM_Island02_CrownLOD01'+(f'_LOD{lod}' if lod else '')+'.npz')));verts=d['vertices_cm'];mask=np.isin(d['material_indices'],[0,2]);tri=d['faces'][mask];cloud=verts[tri].reshape(-1,3)
 unique,inverse=np.unique(np.round(cloud,5),axis=0,return_inverse=True);faces=inverse.reshape(-1,3);edges=np.concatenate([faces[:,[0,1]],faces[:,[1,2]],faces[:,[2,0]]]);graph=coo_matrix((np.ones(len(edges)),(edges[:,0],edges[:,1])),shape=(len(unique),len(unique))).tocsr();count,labels=connected_components(graph,directed=False);flabel=labels[faces[:,0]];leaves=verts[d['faces'][d['material_indices']==(1 if lod==0 else 3)]].reshape(-1,3);leaf=cKDTree(leaves);comps=[]
 all_labels=np.full(len(d['faces']),-1,dtype=np.int32);all_labels[mask]=flabel;np.save(H/f'wood-components-lod{lod}.npy',all_labels)
 for i in range(count):
  ids=np.flatnonzero(labels==i);points=unique[ids];other=cKDTree(unique[labels!=i]);distance,ix=other.query(points);near=leaf.query(points)[0];roles=d['material_indices'][mask][flabel==i];extent=points.max(0)-points.min(0)
  comps.append(dict(component=i,triangles=int((flabel==i).sum()),vertices=len(ids),roles={str(r):int((roles==r).sum()) for r in np.unique(roles)},bounds_m=[points.min(0).tolist(),points.max(0).tolist()],length_m=float(np.linalg.norm(extent)),wood_gap_m=float(distance.min()),leaf_gap_m=float(near.min()),leaf_distance_max_m=float(near.max())))
 rows.append(dict(lod=lod,components=count,component_sizes=sorted([c['triangles'] for c in comps],reverse=True),components_detail=comps))
(H/'source-connectivity.json').write_text(json.dumps(rows,indent=2)+'\n')
for row in rows:
 print(json.dumps(dict(lod=row['lod'],components=row['components'],isolated_candidates=sum(c['wood_gap_m']>.05 and c['leaf_gap_m']>.1 for c in row['components_detail']))))
