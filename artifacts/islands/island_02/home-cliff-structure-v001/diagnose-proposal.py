from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter,map_coordinates
H=Path(__file__).absolute().parent
p=(H/'prepare-section.py').read_text();g={'__file__':str(H/'prepare-section.py')}
exec(p.split('delta=weight*')[0],g)
v,f,xy,radius,weight,base,tx,tz,q=[g[k] for k in ['v','f','xy','radius','weight','base','tx','tz','q']]
before=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);area=np.linalg.norm(before,axis=1);valid=area>1e-8
for smooth in [5,10,20]:
 relief=map_coordinates(gaussian_filter(q['relief_m'],sigma=(smooth,smooth*1.6),mode='nearest'),[tz,tx],order=1,mode='nearest')
 for flatten in [.85,.5,.25,0]:
  for amplitude in [.32,.16,0]:
   delta=weight*(flatten*(base-radius)+amplitude*relief);nv=v.copy();nv[:,:2]+=xy/np.maximum(radius[:,None],1)*delta[:,None];nv=nv.astype(np.float32)
   after=np.cross(nv[f[:,1]].astype(float)-nv[f[:,0]],nv[f[:,2]].astype(float)-nv[f[:,0]]);na=np.linalg.norm(after,axis=1);cos=(before*after).sum(1)/np.maximum(area*na,1e-20)
   print(smooth,flatten,amplitude,'min',round(cos[valid].min(),3),'bad',int((cos[valid]<.1).sum()),'area',round((na[valid]/area[valid]).min(),3),flush=True)
