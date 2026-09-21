"""Rasterize old and refined terrain over the union of the changed footprint."""
from pathlib import Path
import numpy as np,json
H=Path(__file__).parent;R=H.parents[3];S=H.with_name('shoreline-form-v001')
q=json.loads((R/'scripts/game/new_island_water_shore.json').read_text());size=q['size'];bounds=np.asarray(q['bounds_local_cm'])
proposal=np.load(H/'proposal-closed.npz');ids=proposal['affected_faces'];faces=proposal['faces'];old=dict(vertices_cm=np.load(S/'proposal.npz')['vertices']*np.array([100,-100,100]),triangles=np.load(S/'terrain-before.npz')['faces']);new=dict(vertices_cm=proposal['vertices']*np.array([100,-100,100]),triangles=faces)
both=np.concatenate((proposal['before'][faces[ids]],proposal['vertices'][faces[ids]]))*[100,-100,100];lo=both[:,:,:2].min((0,1));hi=both[:,:,:2].max((0,1));arrays=[]
for data in (old,new):
 t=data['vertices_cm'][data['triangles']].astype(float);sel=(t[:,:,2].min(1)<=500)&np.all(t[:,:,:2].max(1)>=lo,axis=1)&np.all(t[:,:,:2].min(1)<=hi,axis=1);t=t[sel];z=np.full((size,size),-q['uncovered_depth_cm'],float)
 for tri in t:
  uv=(tri[:,:2]-bounds[0])/(bounds[1]-bounds[0])*size-.5;a=uv[1]-uv[0];b=uv[2]-uv[0];den=a[0]*b[1]-a[1]*b[0]
  if abs(den)<1e-9:continue
  low=np.maximum(0,np.ceil(uv.min(0)).astype(int));high=np.minimum(size-1,np.floor(uv.max(0)).astype(int))
  if np.any(low>high):continue
  x,y=np.meshgrid(np.arange(low[0],high[0]+1),np.arange(low[1],high[1]+1));dx=x-uv[0,0];dy=y-uv[0,1];u=(dx*b[1]-dy*b[0])/den;w=(a[0]*dy-a[1]*dx)/den;h=tri[0,2]+u*(tri[1,2]-tri[0,2])+w*(tri[2,2]-tri[0,2]);inside=(u>=-1e-8)&(w>=-1e-8)&(u+w<=1+1e-8)&(h<=500);region=z[low[1]:high[1]+1,low[0]:high[0]+1];np.maximum(region,np.where(inside,h,-np.inf),out=region)
 arrays.append(np.clip(-z,0,q['maximum_depth_cm']))
a,b=arrays
# Selected overlapping faces may extend outside the influence rectangle. Their
# unselected neighbours are absent there, so those pixels are not a paired cast.
# Limit replacement to the union footprint, where ALL overlapping faces were read.
yy,xx=np.indices((size,size));xy=bounds[0]+(np.stack([xx,yy],axis=-1)+.5)*(bounds[1]-bounds[0])/size
footprint=np.all(xy>=lo,axis=-1)&np.all(xy<=hi,axis=-1);changed=(abs(a-b)>.001)&footprint
report=dict(result='SHALLOW_CORNER_ATLAS_COMPARISON',changed_raw_geometry_depth_pixels=int(changed.sum()),maximum_depth_delta_cm=float(abs(a-b).max()),source_footprint_bounds_cm=[lo.tolist(),hi.tolist()],size=size,scope='Paired main terrain depth at existing atlas ceiling. Shelf/apron occlusion evaluated separately.')
np.savez_compressed(H/'atlas-comparison.npz',before=a,after=b,changed=changed);(H/'atlas-comparison.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))
