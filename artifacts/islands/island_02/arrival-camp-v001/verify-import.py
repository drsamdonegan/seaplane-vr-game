"""Read-only source-FBX/native topology comparison, including collapsed gable apexes."""
from pathlib import Path
import importlib,json,sys,types,hashlib
import numpy as np
def nearest(a,b):
 return np.concatenate([np.sqrt(((part[:,None,:]-b[None,:,:])**2).sum(axis=2).min(axis=1)) for part in np.array_split(a,max(1,len(a)//128))])
H=Path(__file__).parent;R=H.parents[3]
env=json.loads((R/'scripts/game/env.json').read_text());folder=list(Path(env['blender']).parent.glob('*/scripts/addons_core/io_scene_fbx'));assert len(folder)==1
package=types.ModuleType('_camp_fbx');package.__path__=[str(folder[0])];sys.modules[package.__name__]=package;parser=importlib.import_module('_camp_fbx.parse_fbx')
def child(e,n):return next(x for x in e.elems if x.id==n)
native=json.loads((H/'pending-import.json').read_text());reports={}
for name in json.loads((H/'placements.json').read_text())['meshes']:
 tree,version=parser.parse(str(H/(name+'.fbx')));g=next(x for x in child(tree,b'Objects').elems if x.id==b'Geometry');v=np.asarray(child(g,b'Vertices').props[0]).reshape(-1,3)*[1,-1,1];raw=child(g,b'PolygonVertexIndex').props[0];faces=[];f=[]
 for k in raw:
  f.append(-k-1 if k<0 else k)
  if k<0:faces.append(f);f=[]
 assert not f
 tris=np.array([[f[0],f[i],f[i+1]] for f in faces for i in range(1,len(f)-1)]);pts=v[tris];areas=np.linalg.norm(np.cross(pts[:,1]-pts[:,0],pts[:,2]-pts[:,0]),axis=1)*.5;meaningful=areas>1e-5
 report=dict(source_triangles=len(tris),zero_area_triangles=int((~meaningful).sum()),meaningful_triangles=int(meaningful.sum()),source_fbx_sha256=hashlib.sha256((H/(name+'.fbx')).read_bytes()).hexdigest())
 hit=next((r for k,r in native.items() if k.endswith('.'+name)),None)
 if hit:
  nv=np.array(hit['vertices']);dist=nearest(nv,v);back=nearest(v,nv);report.update(native_triangles=hit['triangles'],max_vertex_error_cm=float(dist.max()),max_source_vertex_omission_cm=float(back.max()))
  narea=0
  for sec in hit['sections']:
   p=np.array(sec['vertices'])[np.array(sec['indices']).reshape(-1,3)];narea+=float(np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1).sum()*.5)
  report.update(source_fan_area_cm2=float(areas.sum()),native_area_cm2=narea,area_relative_error=abs(narea-areas.sum())/areas.sum())
  assert dist.max()<.005 and back.max()<.005 and report['area_relative_error']<.0002,report
 reports[name]=report
(H/'import-geometry-analysis.json').write_text(json.dumps(reports,indent=2));print(json.dumps(reports,indent=2))
