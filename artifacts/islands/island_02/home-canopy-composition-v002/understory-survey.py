"""Inspect existing lower vegetation and rock in the proposed exposed areas."""
from pathlib import Path
import json,gzip
import numpy as np
from scipy.spatial import ConvexHull
from scipy.spatial.transform import Rotation
H=Path(__file__).parent;w=json.loads(gzip.decompress((H/'world-baseline.json.gz').read_bytes()));cfg=json.loads((H/'composition02.json').read_text());rows=[]
for ap,a in w['actors'].items():
 if a['label'].startswith('NAV_Veg_SM_Veg_broadleaf'):continue
 for cp,c in a['components'].items():
  if not c.get('observable_render_eligible') or not c.get('mesh'):continue
  tr=np.array(c['world_transform']);count=c.get('instance_count')
  if count:
   poses=np.array(c['instance_local_transforms']);p=(Rotation.from_quat(tr[3:7]).apply(poses[:,:3]*tr[7:10])+tr[:3])/100
  else:p=tr[:3][None,:]/100
  if not ((p[:,0]>-300)&(p[:,0]<300)&(p[:,1]>-530)&(p[:,1]<120)&(p[:,2]>15)).any():continue
  areas={}
  for o in cfg['openings']:
   poly=np.array(o['polygon_world_xy_m']);poly=poly[ConvexHull(poly).vertices];e=np.roll(poly,-1,axis=0)-poly;n=np.c_[-e[:,1],e[:,0]]/np.linalg.norm(e,axis=1)[:,None]
   inside=(np.min(np.einsum('nki,ki->nk',p[:,None,:2]-poly,n),axis=1)>-cfg['edge_feather_m'])&(p[:,2]>15)
   if inside.any():areas[o['name']]=dict(instances=int(inside.sum()),height_range_m=[float(p[inside,2].min()),float(p[inside,2].max())])
  if areas:rows.append(dict(label=a['label'],actor=ap,component=cp,mesh=c['mesh'],total_instances=count or 1,areas=areas))
r=dict(result='EXISTING_EXPOSED_AREA_DRESSING_SURVEY',rows=rows,native_verification_pending=True)
(H/'understory-survey.json').write_text(json.dumps(r,indent=2));print(json.dumps(rows,indent=2))
