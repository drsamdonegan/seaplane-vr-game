"""Compare the retained vertical depth atlas with the changed geometry footprint."""
from pathlib import Path
import numpy as np,json,hashlib
H=Path(__file__).parent;R=H.parents[3];S=H.with_name('shoreline-form-v001');Q=H.with_name('coast-substrate-v001')
q=json.loads((R/'scripts/game/new_island_water_shore.json').read_text());size=q['size'];bounds=np.asarray(q['bounds_local_cm'])
f=np.load(S/'terrain-before.npz')['faces'];v=np.load(S/'proposal.npz')['vertices'];p=np.load(Q/'corner-proposal.npz');w=p['vertices'];ids=p['affected_faces']
both=np.concatenate((v[f[ids]],w[f[ids]]))*[100,-100,100];lo=both[:,:,:2].min((0,1));hi=both[:,:,:2].max((0,1));arrays=[]
for vert in (v,w):
 t=vert[f]*[100,-100,100];sel=(t[:,:,2].min(1)<=500)&np.all(t[:,:,:2].max(1)>=lo,axis=1)&np.all(t[:,:,:2].min(1)<=hi,axis=1);t=t[sel];z=np.full((size,size),-q['uncovered_depth_cm'],float)
 for tri in t:
  uv=(tri[:,:2]-bounds[0])/(bounds[1]-bounds[0])*size-.5;a=uv[1]-uv[0];b=uv[2]-uv[0];den=a[0]*b[1]-a[1]*b[0]
  if abs(den)<1e-9:continue
  low=np.maximum(0,np.ceil(uv.min(0)).astype(int));high=np.minimum(size-1,np.floor(uv.max(0)).astype(int))
  if np.any(low>high):continue
  x,y=np.meshgrid(np.arange(low[0],high[0]+1),np.arange(low[1],high[1]+1));dx=x-uv[0,0];dy=y-uv[0,1];u=(dx*b[1]-dy*b[0])/den;wgt=(a[0]*dy-a[1]*dx)/den;h=tri[0,2]+u*(tri[1,2]-tri[0,2])+wgt*(tri[2,2]-tri[0,2]);inside=(u>=-1e-8)&(wgt>=-1e-8)&(u+wgt<=1+1e-8)&(h<=500);region=z[low[1]:high[1]+1,low[0]:high[0]+1];np.maximum(region,np.where(inside,h,-np.inf),out=region)
 arrays.append(np.clip(-z,0,q['maximum_depth_cm']))
a,b=arrays;changed=abs(a-b)>.001
report=dict(result='ARCH_RECESS_ATLAS_COMPARISON',changed_raw_geometry_depth_pixels=int(changed.sum()),maximum_depth_delta_cm=float(abs(a-b).max()),source_footprint_bounds_cm=[lo.tolist(),hi.tolist()],size=size,scope='Paired vertical height raster at existing atlas resolution/ceiling. This checks changed main terrain; unchanged shelf/apron can further occlude changes. Not a refracted-ray volume representation.')
np.savez_compressed(H/'atlas-comparison.npz',before=a,after=b,changed=changed);(H/'atlas-comparison.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))
