"""Audit a source-local mask for scanned ground charts, independent of canopy motion."""
from pathlib import Path
import json,gzip,numpy as np,hashlib
H=Path(__file__).absolute().parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
d=read(H/'root-inputs.json');rects=read(H.with_name('home-root-natural-v001')/'config.json')['ground_uv_rects'];rows=[]
for mesh,info in d['meshes'].items():
 p=H/info['file'];assert hashlib.sha256(p.read_bytes()).hexdigest()==info['sha256']
 for raw in json.loads(gzip.decompress(p.read_bytes())):
  v=np.array(raw['vertices']);f=np.array(raw['triangles']).reshape(-1,3);uv=np.array(raw['uvs']);cent=uv[f].mean(1);mask=np.zeros(len(f),bool)
  for x0,y0,x1,y1 in rects:mask|=(cent[:,0]>=x0)&(cent[:,0]<=x1)&(cent[:,1]>=y0)&(cent[:,1]<=y1)
  mask&=(v[f,2].max(1)<45);assert mask.any();rows.append(dict(mesh=mesh,lod=raw['lod'],ground_triangles=int(mask.sum()),maximum_ground_local_z_cm=float(v[f[mask],2].max()),total_root_triangles=len(f)))
code='// Remove only the scanned soil atlas charts at the foot of the tree.\n// The original trunk, root fit, normal correction and crown breeze stay intact.\nfloat a=step(0.15,UV.x)*step(UV.x,0.292)*step(0.044,UV.y)*step(UV.y,0.307);\nfloat b=step(0.896,UV.x)*step(UV.x,0.987)*step(0.744,UV.y)*step(UV.y,0.996);\nreturn 1.0-max(a,b)*(1.0-step(45.0,P.z));\n'
proposal=dict(result='ROOT_SOIL_CHART_MASK_PROPOSED',rectangles=rects,maximum_local_z_cm=45,code=code,groups=d['groups'],materials=list(d['materials']),mesh_checks=rows,scope='Remove scanned soil skirt fragments that protrude through the larger island cliff; keep all tree placement, terrain, root deformation, bark normals and foliage unchanged.',whole_goal_accepted=False,geometry_study_rejected_for_delivery=True)
(H/'root-mask-proposal.json').write_text(json.dumps(proposal,indent=2));print('Verified',len(rows),'root LOD sections from',len(d['meshes']),'meshes; proposal affects',len(d['materials']),'home-only materials.')
