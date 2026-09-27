"""Preserve each stone's existing embed while following the softened bank."""
from pathlib import Path
import numpy as np,json,collections
from scipy.spatial.transform import Rotation
import matplotlib.tri as mtri
H=Path(__file__).parent;d=np.load(H/'flank-proposal.npz');a=d['original_vertices'];b=d['vertices'];tri=mtri.Triangulation(a[:,0],-a[:,1],d['faces']);old=mtri.LinearTriInterpolator(tri,a[:,2]);new=mtri.LinearTriInterpolator(tri,b[:,2]);survey=json.loads((H/'dressing-inspection.json').read_text());rows=[];other=[]
for item in survey['items']:
 t=np.array(item['world_transform']);local=np.array(survey['meshes'][item['mesh']]['vertices']);world=Rotation.from_quat(t[3:7]).apply(local*t[7:])+t[:3];p=world.copy();p[:,:2]-=[234000,312000];p[:,:2]=p[:,:2]@np.array([[.8,.6],[-.6,.8]]);p/=100
 before=old(p[:,0],p[:,1]);after=new(p[:,0],p[:,1]);valid=~(np.ma.getmaskarray(before)|np.ma.getmaskarray(after))
 if not valid.any():continue
 change=(after-before).filled(0)
 if abs(change).max()<.001:continue
 # Compare first bed contact using all mesh vertices, retaining pre-existing burial.
 support_before=float(np.max(before[valid]-p[valid,2]));support_after=float(np.max(after[valid]-p[valid,2]));delta=support_after-support_before
 if abs(delta)<.001:continue
 if not any(k in item['label'] for k in ['Dressing_pebble','ReefShelf']):
  other.append(dict(label=item['label'],delta_m=delta));continue
 assert item['instance']>=0
 nt=item['local_transform'].copy();nt[2]+=delta*100
 rows.append(dict(actor=item['actor'],label=item['label'],component=item['component'],instance=item['instance'],mesh=item['mesh'],old_transform=item['local_transform'],new_transform=nt,vertical_delta_cm=delta*100,prior_embed_cm=support_before*100,source_world_transform=item['world_transform']))
assert all(r['label']=='Island02_BarrelJetty' for r in other),other # Floating modules follow water, not the seabed.
r=dict(result='VERTICAL_STONE_CONTACT_PROPOSAL',rows=rows,counts=dict(collections.Counter(r['label'] for r in rows)),maximum_lower_cm=max([-r['vertical_delta_cm'] for r in rows],default=0),maximum_raise_cm=max([r['vertical_delta_cm'] for r in rows],default=0),method='Exact triangle height interpolation over all transformed stone vertices; preserve maximum previous bed intersection. Vertical translation only.',other_affected=other)
(H/'stone-proposal.json').write_text(json.dumps(r,indent=2));print({k:v for k,v in r.items() if k!='rows'})
