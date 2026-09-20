"""All-LOD analytic root displacements against inspected native world-axis clamps."""
import json,numpy as np,math,hashlib
from pathlib import Path
H=Path(__file__).parent
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
src=json.loads((H/'root-source-manifest.json').read_text());groups=json.loads((H/'groups.json').read_text());lim=json.loads((H/'root-limits.json').read_text())['materials'];cache={};rows=[];dependencies={}
for row in src['placements']:
 key=row['variant'];vs=[]
 if key not in cache:
  folder=H.with_name('twig-continuity-v001')/('SM_Island02_'+key)/'export-1';m=json.loads((folder/'manifest.json').read_text())
  for lod in m['rows']:
   p=Path(lod['arrays']);assert sha(p)==lod['arrays_sha256'];dependencies[str(p)]=sha(p);v=np.load(p)['vertices_cm'];vs.append(v[v[:,2]<65])
  cache[key]=vs
 else:vs=cache[key]
 angle=math.radians(row['yaw_deg']-36.86989764584402);rot=np.array([[math.cos(angle),-math.sin(angle),0],[math.sin(angle),math.cos(angle),0],[0,0,1]]);maxima=[]
 for v in vs:
  t=np.clip((v[:,2]-3)/62,0,1);w=1-t*t*(3-2*t);delta=np.column_stack([v[:,0]*row['root_width_delta'],v[:,1]*row['root_width_delta'],np.full(len(v),-row['root_depth_local_cm'])])*w[:,None];delta=(delta*np.asarray(row['scale']))@rot.T;maxima.append(np.abs(delta).max(0).tolist())
 material=next(g for g in groups if g['component']==row['component'])['materials'][0];limit=lim[material]['max_wpo_cm'];maximum=float(np.max(maxima));rows.append(dict(index=row['index'],material=material,lod_max_axes_cm=maxima,material_limit_cm=limit,root_max_cm=maximum,conservative_with_breeze_cm=maximum+10,fits=maximum+10<=limit))
engine=Path('C:/Program Files/Epic Games/UE_5.8/Engine/Shaders/Private/MaterialTemplate.ush');assert 'clamp(InOffset, -MaxWPODim.xxx, MaxWPODim.xxx)' in engine.read_text();failures=[r for r in rows if not r['fits']];assert not failures,failures
r=dict(result='ROOT03_ALL_LOD_DISPLACEMENT_WITHIN_CURRENT_NATIVE_CLAMPS',source_sha256=src['source_sha256'],engine_source=str(engine),engine_sha256=sha(engine),array_dependencies=dependencies,scope='All actual source vertices of all4LODs, world-axis absolute root displacement plus conservative10cm breeze; actual engine clamps each world axis.',rows=rows,failures=failures)
(H/'root-displacement-final.json').write_text(json.dumps(r,indent=2));print(dict(result=r['result'],plants=len(rows),maximum_with_breeze_cm=max(x['conservative_with_breeze_cm'] for x in rows)))
