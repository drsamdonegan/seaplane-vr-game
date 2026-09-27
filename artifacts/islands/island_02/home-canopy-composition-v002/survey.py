"""Offline composition survey from the saved H223 scene; no native mutation."""
from pathlib import Path
import json,gzip,hashlib
import numpy as np
from scipy.spatial.transform import Rotation
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
H=Path(__file__).parent;P=H.with_name('home-geology-v001')
w=json.loads(gzip.decompress((H/'world-baseline.json.gz').read_bytes()))
old={x['label']:x for x in json.loads((P/'canopy-inspection.json').read_text())}
groups=[];points=[];terrain=[]
for ap,a in w['actors'].items():
 for cp,c in a['components'].items():
  if a['label'].startswith('NAV_Veg_SM_Veg_broadleaf') and c.get('instance_count'):
   poses=np.array(c['instance_local_transforms']);tr=np.array(c['world_transform']);xyz=Rotation.from_quat(tr[3:7]).apply(poses[:,:3]*tr[7:10])+tr[:3]
   extent=old[a['label']]['bounds'];height=2*extent[2]*poses[:,9]*tr[9]/100
   groups.append(dict(actor=ap,label=a['label'],component=cp,mesh=c['mesh'],materials=c['materials'],component_transform=tr.tolist(),transforms=poses.tolist(),world_roots_m=(xyz/100).tolist(),estimated_height_m=height.tolist(),bounds_source='H198 geometry box extent; re-inspect current native asset before authoring'))
   points.extend(np.c_[xyz/100,height])
  if c.get('observable_render_eligible') and c.get('mesh') and any(k in a['label'] for k in ['Plateau','Crest','Ridge','GladeRock','GladeScrub']):
   terrain.append(dict(actor=ap,label=a['label'],component=cp,mesh=c['mesh'],materials=c['materials'],pose=c['world_transform']))
p=np.array(points);assert len(groups)==18 and len(p)==3770
fig,axes=plt.subplots(1,2,figsize=(15,8),layout='constrained')
for ax,values,title in zip(axes,[p[:,2],p[:,3]],['Current rooted woodland — ground height','Current rooted woodland — estimated tree height']):
 im=ax.scatter(p[:,0],p[:,1],c=values,s=10,cmap='terrain' if 'ground' in title else 'YlGn',vmin=0 if 'ground' in title else 2)
 for i,g in enumerate(json.loads((P/'canopy-plan.json').read_text())['openings']):
  ax.scatter(g['x'],g['y'],marker='x',s=90,c='black');ax.annotate(f'Glade {i+1}',(g['x'],g['y']),xytext=(4,4),textcoords='offset points')
 ax.set(aspect='equal',xlabel='Unreal world X (m)',ylabel='Unreal world Y (m)',title=title);fig.colorbar(im,ax=ax,label='metres')
fig.savefig(H/'canopy-survey.png',dpi=140);plt.close(fig)
r=dict(result='H223_CANOPY_OFFLINE_SURVEY',source_world_sha256=hashlib.sha256((H/'world-baseline.json.gz').read_bytes()).hexdigest(),groups=groups,terrain_context=terrain,trees=len(p),root_bounds_m=[p[:,:3].min(0).tolist(),p[:,:3].max(0).tolist()],estimated_height_quantiles_m=np.quantile(p[:,3],[0,.1,.5,.9,1]).tolist(),native_inspection_pending=True)
(H/'canopy-survey.json').write_text(json.dumps(r,indent=2));print({k:v for k,v in r.items() if k not in ['groups','terrain_context']})
