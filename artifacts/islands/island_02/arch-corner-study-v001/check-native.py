from pathlib import Path
import json,numpy as np
from scipy.spatial import cKDTree
H=Path(__file__).parent
r=json.loads((H/'native-import.json').read_text());rows=[]
for m in r['meshes']:
 name=m['asset'].split('.')[-1];a=np.load(H/(name+'-expectations.npz'))
 v=a['vertices_cm'];t=a['triangles'];materials=a['material_indices'];tree=cKDTree(v);maximum=0.;count=0
 for sec in m['sections']:
  p=np.fromfile(sec['files']['positions']['path'],dtype='<f4').reshape(-1,3);i=np.fromfile(sec['files']['indices']['path'],dtype='<u4').reshape(-1,3)
  d,j=tree.query(p);maximum=max(maximum,float(d.max()));assert maximum<.001,'Imported scale/orientation/positions differ'
  # Canonical coordinate triangles preserve duplicates across split UV vertices.
  def signature(tri):
   pts=np.round(tri,2);pts=np.sort(pts.view([('x',pts.dtype),('y',pts.dtype),('z',pts.dtype)]).reshape(-1,3),axis=1).view(pts.dtype).reshape(-1,9)
   return sorted(map(tuple,pts.tolist()))
  assert signature(v[j[i]])==signature(v[t[materials==sec['section']]]),'Triangle connectivity/material section differs'
  count+=len(i)
 rows.append(dict(mesh=name,triangles=count,max_position_error_cm=maximum))
out=dict(result='COARSE_NATIVE_SHAPE_PASS',meshes=rows,scope='Matched triangle coordinates and material sections; no production normals, UV, colour, topology or collision acceptance.')
(H/'native-shape-check.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
