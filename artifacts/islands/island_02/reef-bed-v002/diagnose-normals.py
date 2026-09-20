from pathlib import Path
import json,gzip,numpy as np
from scipy.spatial import cKDTree
H=Path(__file__).parent;native=json.loads(gzip.decompress((H/'native-mesh-buffers.json.gz').read_bytes()));rows=[]
for d in native:
 lod=d['lod']
 with np.load(H/('ledge-lod'+str(lod)+'-expected.npz')) as z:e={k:z[k] for k in z.files}
 v=np.array(d['vertices']);faces=np.array(d['indices']).reshape(-1,3);norm=np.array(d['normals']);dist,ids=cKDTree(e['vertices_cm']).query(v);sf={tuple(sorted(x)):i for i,x in enumerate(e['triangles'])};records=[]
 for face in faces:
  mapped=ids[face];si=sf[tuple(sorted(mapped))]
  for vi,sourcei in zip(face,mapped):
   j=int(np.flatnonzero(e['triangles'][si]==sourcei)[0]);a=norm[vi];b=e['corner_normals'][si,j];angle=float(np.degrees(np.arccos(np.clip(np.dot(a,b)/np.linalg.norm(a)/np.linalg.norm(b),-1,1))));records.append(dict(native_vertex=int(vi),source_vertex=int(sourcei),angle=angle,component_error=float(abs(a-b).max()),native=a.tolist(),source=b.tolist(),source_length=float(np.linalg.norm(b)),native_length=float(np.linalg.norm(a))))
 vals=[r['angle'] for r in records];rows.append(dict(lod=lod,angles_percentiles=np.percentile(vals,[0,50,95,99,100]).tolist(),worst=sorted(records,key=lambda x:x['angle'],reverse=True)[:6]))
(H/'normal-diagnosis.json').write_text(json.dumps(rows,indent=2)+'\n');print(json.dumps(rows,indent=2))
