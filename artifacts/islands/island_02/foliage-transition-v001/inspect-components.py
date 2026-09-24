"""Read-only topology analysis of previously exported source arrays."""
from pathlib import Path
import numpy as np,json
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
H=Path(__file__).parent;d=np.load(H.with_name('twig-continuity-v001')/'SM_Island02_Crown_A01/export-1/LOD0/SM_Island02_Twig01_Crown_A01.npz');v=d['vertices_cm'].astype(np.float64)*.01;faces=d['faces'][d['material_indices']==1];rows=[]
for tolerance in (1e-7,1e-6,1e-5):
 p=v[faces].reshape(-1,3);_,idx,inv=np.unique(np.round(p/tolerance).astype(np.int64),axis=0,return_index=True,return_inverse=True);f=inv.reshape(-1,3);x=p[idx];edges=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);count,labels=connected_components(coo_matrix((np.ones(len(edges)),(edges[:,0],edges[:,1])),shape=(len(x),len(x))),directed=False);labs=labels[f[:,0]];unique,counts=np.unique(labs,return_counts=True);hist=np.unique(counts,return_counts=True);samples=[];plane_errors=[]
 for group in unique:
  ids=np.flatnonzero(labs==group);points=x[np.unique(f[ids])];c=points-points.mean(0);_,_,axis=np.linalg.svd(c,full_matrices=False);plane_errors.append(np.max(np.abs(c@axis[-1])))
  if 7<=len(ids)<=9 and len(samples)<2:samples.append(dict(triangles=len(ids),points=points.tolist(),max_plane_deviation_m=float(plane_errors[-1])))
 rows.append(dict(tolerance_m=tolerance,components=count,histogram=dict(zip(map(int,hist[0]),map(int,hist[1]))),plane_error_percentiles_m=np.percentile(plane_errors,[0,50,90,99,100]).tolist(),samples=samples))
(H/'component-inspection.json').write_text(json.dumps(rows,indent=2)+'\n');print(json.dumps(rows,indent=2))
