"""Compare every source/native triangle including UVs by material role."""
from pathlib import Path
import json,hashlib,numpy as np
H=Path(__file__).parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def canon(x):
 # Index order/winding may change across FBX conversion; compare each face's corners.
 keys=np.round(x*np.array([1000,1000,1000,100000,100000])).astype(np.int64)
 order=np.lexsort(tuple(keys[:,:,i] for i in range(4,-1,-1)),axis=1);keys=np.take_along_axis(keys,order[:,:,None],axis=1).reshape(len(x),15)
 return keys[np.lexsort(tuple(keys[:,i] for i in range(14,-1,-1)))]
rows=[]
for key,name in [('TENT','SM_CoveCamp_Tent02'),('BEDROLL','SM_CoveCamp_Bedroll04')]:
 s=np.load(H/(name+'.npz'));v=s['vertices_cm'];t=s['triangles'];mi=s['material_indices'];uv=s['corner_uv'].copy();uv[:,:,1]=1-uv[:,:,1];record=read(H/('import-'+key+'.json'));sections=[]
 for section in record['sections']:
  files=section['files']
  for r in files.values():assert hashlib.sha256(Path(r['path']).read_bytes()).hexdigest()==r['sha256']
  nv=np.fromfile(files['positions']['path'],np.float32).reshape(-1,3);nu=np.fromfile(files['uv']['path'],np.float32).reshape(-1,2);nt=np.fromfile(files['indices']['path'],np.uint32).reshape(-1,3);mask=mi==section['section'];a=np.concatenate((v[t[mask]],uv[mask]),axis=2);b=np.concatenate((nv[nt],nu[nt]),axis=2)
  assert a.shape==b.shape,(key,section['section'],a.shape,b.shape);assert np.array_equal(canon(a),canon(b)),(key,section['section'],'Triangle/UV signatures differ')
  sections.append(dict(section=section['section'],triangles=len(nt),every_triangle_and_uv_matches=True))
 rows.append(dict(mesh=name,triangles=len(t),sections=sections))
result=dict(result='CAMP02_GEOMETRY_UV_PASS',meshes=rows,position_quantization_cm=.001,uv_quantization=.00001,scope='Every triangle corner position and UV, grouped per material; quantized comparison. Does not establish contact, visual quality or performance.');(H/'native-fidelity.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
