"""Read-only entrance-region comparison; not an authored texture or scene mutation."""
from pathlib import Path
import numpy as np,json
from PIL import Image
from scipy.ndimage import map_coordinates
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
H=Path(__file__).parent;R=H.parents[3];bounds=np.array([[-11000.,10000.],[11000.,20500.]])
size=np.array([550,263]);z=np.full((size[1],size[0]),-4500.);cover=np.zeros(z.shape,bool)
for name in ['DeepSeabed','OuterShelf','EntranceSeabed']:
 p=H/('EntranceSeabed-geometry.npz' if name=='EntranceSeabed' else 'SM_NAV_'+name+'-source.npz');d=np.load(p);v=d['vertices'].copy()*100;v[:,1]*=-1;tri=v[d['triangles']];xy=(tri[:,:,:2]-bounds[0])/(bounds[1]-bounds[0])*size-.5
 for t,q in zip(tri,xy):
  low=np.maximum(0,np.ceil(q.min(0)).astype(int));high=np.minimum(size-1,np.floor(q.max(0)).astype(int))
  if np.any(low>high):continue
  x,y=np.meshgrid(np.arange(low[0],high[0]+1),np.arange(low[1],high[1]+1));a=q[1]-q[0];b=q[2]-q[0];den=a[0]*b[1]-a[1]*b[0]
  if abs(den)<1e-9:continue
  dx=x-q[0,0];dy=y-q[0,1];u=(dx*b[1]-dy*b[0])/den;w=(a[0]*dy-a[1]*dx)/den;inside=(u>=-1e-8)&(w>=-1e-8)&(u+w<=1+1e-8);h=t[0,2]+u*(t[1,2]-t[0,2])+w*(t[2,2]-t[0,2]);region=z[low[1]:high[1]+1,low[0]:high[0]+1];np.maximum(region,np.where(inside,h,-np.inf),out=region);cover[low[1]:high[1]+1,low[0]:high[0]+1]|=inside
x,y=np.meshgrid((np.arange(size[0])+.5)/size[0]*(bounds[1,0]-bounds[0,0])+bounds[0,0],(np.arange(size[1])+.5)/size[1]*(bounds[1,1]-bounds[0,1])+bounds[0,1]);uv=np.array([(x+30000)/60000,(y+39250)/57000]);image=np.asarray(Image.open(R/'artifacts/environment/continuation/lagoon-bathymetry-v1/T_LagoonBathymetry.png')).astype(float)/255
if image.ndim==3:image=image[:,:,0]
old=map_coordinates(image,[uv[1]*image.shape[0]-.5,uv[0]*image.shape[1]-.5],order=1,mode='nearest')**2*5000;actual=np.clip(-z,0,5000);diff=old-actual
fig,axs=plt.subplots(1,3,figsize=(16,5));extent=[*bounds[:,0]/100,*bounds[:,1]/100]
for ax,a,title,cmap,lim in zip(axs,[actual/100,old/100,diff/100],['Current joined bed depth','Legacy home atlas depth','Atlas minus actual depth'],['viridis_r','viridis_r','coolwarm'],[(0,45),(0,45),(-20,20)]):
 im=ax.imshow(a,origin='lower',extent=extent,cmap=cmap,vmin=lim[0],vmax=lim[1]);ax.set(title=title,xlabel='Unreal X metres',ylabel='Unreal Y metres');fig.colorbar(im,ax=ax,label='metres')
fig.tight_layout();fig.savefig(H/'depth-diagnostic.png',dpi=130)
mask=cover&(x>-4200)&(x<4200)&(y>12000)&(y<15335);report=dict(scope='Read-only diagnostic, current three entrance beds only; not a full-island replacement atlas',world_bounds_cm=bounds.tolist(),coverage_fraction=float(cover.mean()),central_entrance=dict(samples=int(mask.sum()),median_abs_error_cm=float(np.median(abs(diff[mask]))),max_abs_error_cm=float(abs(diff[mask]).max()),atlas_deeper_than_actual_fraction=float((diff[mask]>100).mean())),note='Runtime uses min(scene depth, atlas depth); an overly deep atlas alone does not prove it causes the remaining facets. Verify native attribution before editing.')
(H/'depth-diagnostic.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))
