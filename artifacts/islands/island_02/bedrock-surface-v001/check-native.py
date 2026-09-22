from pathlib import Path
import json,numpy as np
H=Path(__file__).parent
def signature(t):
 # Preserve winding; cyclically rotate each triangle to its minimum coordinate.
 q=np.rint(t*100).astype(np.int64)
 rows=[]
 for tri in q:
  a=[tuple(x) for x in tri];k=min(range(3),key=lambda j:a[j]);rows.append(tuple(a[k:]+a[:k]))
 return sorted(rows)
rows=[]
for m in json.loads((H/'native-import.json').read_text())['meshes']:
 name=m['asset'].split('.')[-1];d=np.load(H/(name+'-expectations.npz'));count=0
 for sec in m['sections']:
  p=np.fromfile(sec['files']['positions']['path'],dtype='<f4').reshape(-1,3);i=np.fromfile(sec['files']['indices']['path'],dtype='<u4').reshape(-1,3)
  expected=d['vertices_cm'][d['triangles'][d['material_indices']==sec['source_material_index']]]
  assert signature(p[i])==signature(expected),'Oriented triangle positions/material section differ at .01cm precision'
  count+=len(i)
 rows.append(dict(mesh=name,triangles=count))
result=dict(result='COARSE_NATIVE_SHAPE_PASS',meshes=rows,coordinate_precision_cm=.01,scope='Oriented triangle coordinates and material sections only; no full topology, normals, UV or collision acceptance.')
(H/'native-shape-check.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
