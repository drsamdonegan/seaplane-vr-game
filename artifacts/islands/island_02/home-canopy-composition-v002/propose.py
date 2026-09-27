"""Offline woodland composition using current rooted trees. Native/source pending."""
from pathlib import Path
import json,hashlib,sys
import numpy as np
from scipy.spatial import ConvexHull
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
H=Path(__file__).parent;cfg=json.loads((H/(sys.argv[1] if len(sys.argv)>1 else 'composition.json')).read_text());survey=json.loads((H/'canopy-survey.json').read_text());stem=cfg['proposal_stem']
assert not (H/(stem+'.json')).exists()
def smooth(t):
 t=np.clip(t,0,1);return t*t*(3-2*t)
groups=[];removed=[];before=[];after=[];counts={x['name']:0 for x in cfg['openings']}
for g in survey['groups']:
 p=np.array(g['world_roots_m']);poses=np.array(g['transforms']);xy=p[:,:2];edge=np.full(len(p),-np.inf);owner=np.zeros(len(p),int)
 for j,o in enumerate(cfg['openings']):
  poly=np.array(o['polygon_world_xy_m']);poly=poly[ConvexHull(poly).vertices];sides=np.roll(poly,-1,axis=0)-poly;normal=np.c_[-sides[:,1],sides[:,0]]/np.linalg.norm(sides,axis=1)[:,None]
  distance=np.min(np.einsum('nki,ki->nk',xy[:,None,:]-poly,normal),axis=1)
  # Low-frequency modulation breaks a straight clearing edge without a planting grid.
  distance+=2.8*np.sin(xy[:,0]/9.7+xy[:,1]/12.1+j*.91)+1.7*np.sin(xy[:,0]/4.8-xy[:,1]/7.3)
  take=distance>edge;edge[take]=distance[take];owner[take]=j
 strength=smooth((edge+cfg['edge_feather_m'])/(cfg['edge_feather_m']+5))
 seed=np.mod(np.sin(xy[:,0]*12.9898+xy[:,1]*78.233)*43758.5453,1)
 remove=seed<strength*(1-cfg['core_keep_fraction'])
 height=np.ones(len(p));width=np.ones(len(p))
 for mass in cfg['woodland_masses']:
  d=(xy-np.array(mass['centre_xy_m']))/mass['radii_m'];weight=np.exp(-np.sum(d*d,axis=1)*1.5)
  height=np.maximum(height,1+(mass['height_factor']-1)*weight);width=np.maximum(width,1+(mass['width_factor']-1)*weight)
 # A soft low-tree edge around exposed areas; never collapse a tree to zero scale.
 height*=1-.32*strength;width*=1-.14*strength
 result=poses.copy();result[:,7:9]*=width[:,None];result[:,9]*=height
 ids=np.flatnonzero(~remove);rows=result[ids];assert np.array_equal(rows[:,:7],poses[ids,:7])
 for i in np.flatnonzero(remove):
  name=cfg['openings'][owner[i]]['name'];counts[name]+=1
  removed.append(dict(actor=g['actor'],component=g['component'],index=int(i),transform=poses[i].tolist(),world_root_m=p[i].tolist(),opening=name,weight=float(strength[i]),edge_distance_m=float(edge[i])))
 groups.append(dict(actor=g['actor'],label=g['label'],component=g['component'],mesh=g['mesh'],materials=g['materials'],component_transform=g['component_transform'],before=g['transforms'],after=rows.tolist(),retained_source_indices=ids.tolist(),height_factor_range=[float(height.min()),float(height.max())],width_factor_range=[float(width.min()),float(width.max())]))
 old_height=np.array(g['estimated_height_m']);before.extend(np.c_[p,old_height]);after.extend(np.c_[p[ids],old_height[ids]*height[ids]])
a=np.array(before);b=np.array(after);r=dict(result='OFFLINE_WOODLAND_COMPOSITION_PROPOSAL',source_authored=False,native_applied=False,world_sha256=survey['source_world_sha256'],parameters=cfg,trees_before=len(a),trees_after=len(b),removed_count=len(removed),removed_by_opening=counts,roots_and_rotation_exact=True,groups=groups,removed=removed,estimated_after_height_quantiles_m=np.quantile(b[:,3],[0,.1,.5,.9,1]).tolist())
(H/(stem+'.json')).write_text(json.dumps(r,indent=2));fig,axes=plt.subplots(1,2,figsize=(15,8),layout='constrained')
for ax,p,title in zip(axes,[a,b],['Saved dense woodland','Proposed woodland masses and rocky breaks']):
 im=ax.scatter(p[:,0],p[:,1],c=p[:,3],s=np.maximum(6,p[:,3]*1.5),cmap='YlGn',vmin=2,vmax=20)
 if ax==axes[1]:
  for o in cfg['openings']:
   poly=np.array(o['polygon_world_xy_m']);centre=poly.mean(0);ax.annotate(o['name'],centre,fontsize=7,ha='center')
 ax.set(aspect='equal',xlabel='Unreal world X (m)',ylabel='Unreal world Y (m)',title=title)
fig.colorbar(im,ax=axes,label='Estimated tree height (m)');fig.savefig(H/(stem+'-plan.png'),dpi=140);plt.close(fig)
print({k:v for k,v in r.items() if k not in ['parameters','groups','removed']})
