"""Read-only vertical optical envelope at the existing home atlas pixel centres."""
from pathlib import Path
import numpy as np,json
H=Path(__file__).parent;d=np.load(H/'proposal03.npz');f=d['triangles'];B=H.parents[3]/'artifacts/environment/continuation/lagoon-bathymetry-v1';config=json.loads((B/'manifest.json').read_text());size=config['size'];bounds=np.array(config['bounds_cm'])*.01;step=(bounds[1]-bounds[0])/size
def raster(vertices):
 v=vertices*np.array([1,-1,1]);v[:,1]-=90.25;t=v[f];uv=(t[:,:,:2]-bounds[0])/step-.5;lo=np.ceil(uv.min(1)).astype(int);hi=np.floor(uv.max(1)).astype(int);eligible=np.all(hi>=lo,axis=1)&np.all(hi>=0,axis=1)&np.all(lo<size,axis=1);indices=np.flatnonzero(eligible);height=np.full((size,size),-np.inf)
 for i in indices:
  mn=np.maximum(lo[i],0);mx=np.minimum(hi[i],size-1);xx,yy=np.meshgrid(np.arange(mn[0],mx[0]+1),np.arange(mn[1],mx[1]+1));p=np.c_[xx.ravel(),yy.ravel()];a,b,c=uv[i];ab=b-a;ac=c-a;det=ab[0]*ac[1]-ab[1]*ac[0]
  if abs(det)<1e-10:continue
  q=p-a;u=(q[:,0]*ac[1]-q[:,1]*ac[0])/det;w=(ab[0]*q[:,1]-ab[1]*q[:,0])/det;inside=(u>=-1e-8)&(w>=-1e-8)&(u+w<=1+1e-8)
  if not inside.any():continue
  p=p[inside];z=t[i,0,2]+u[inside]*(t[i,1,2]-t[i,0,2])+w[inside]*(t[i,2,2]-t[i,0,2]);np.maximum.at(height,(p[:,1],p[:,0]),z)
 return height
old=raster(d['previous_vertices']);new=raster(d['vertices']);valid=np.isfinite(old)&np.isfinite(new);difference=np.zeros_like(old);difference[valid]=abs(np.minimum(old[valid],0)-np.minimum(new[valid],0));changed=(difference>.001);report=dict(result='HOME_ATLAS_GRID_ENVELOPE_COMPARISON',covered_before=int(np.isfinite(old).sum()),covered_after=int(np.isfinite(new).sum()),coverage_changed=int((np.isfinite(old)!=np.isfinite(new)).sum()),changed_submerged_pixels=int(changed.sum()),maximum_submerged_change_m=float(difference.max()),atlas_size=size,scope='Rear03 contribution at the existing optical-atlas pixel centres; existing four atlas bed owners and shader graph are unchanged.')
np.savez_compressed(H/'column-envelope.npz',before=old,after=new,changed=changed);(H/'column-envelope.json').write_text(json.dumps(report,indent=2));print(report)
