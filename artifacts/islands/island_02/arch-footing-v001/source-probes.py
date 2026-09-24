"""Independent axis-X intersection against exact exported triangle coordinates."""
from pathlib import Path
import numpy as np,json
H=Path(__file__).parent;rows=[];datasets=[]
for folder in (H.with_name('shoreline-form-v001'),H):
 d=np.load(folder/'native-expectations.npz');t=d['vertices_cm'][d['triangles']].astype(float)/100;pick=(t[:,:,1].min(1)<151)&(t[:,:,1].max(1)>39)&(t[:,:,2].min(1)<0)&(t[:,:,2].max(1)>-23);t=t[pick];datasets.append(t)
def hit(t,y,z,side):
 keep=(t[:,:,1].min(1)<=y)&(t[:,:,1].max(1)>=y)&(t[:,:,2].min(1)<=z)&(t[:,:,2].max(1)>=z);t=t[keep];a=t[:,1]-t[:,0];b=t[:,2]-t[:,0];den=a[:,1]*b[:,2]-a[:,2]*b[:,1];ok=abs(den)>1e-12;t=t[ok];a=a[ok];b=b[ok];den=den[ok];dy=y-t[:,0,1];dz=z-t[:,0,2];u=(dy*b[:,2]-dz*b[:,1])/den;v=(a[:,1]*dz-a[:,2]*dy)/den;x=t[:,0,0]+u*a[:,0]+v*b[:,0];ok=(u>=-1e-8)&(v>=-1e-8)&(u+v<=1+1e-8)&(x*side>0)&(x*side<60)
 if not np.any(ok):return None
 distance=float((x[ok]*side).min());return dict(position_m=[distance*side,y,z],distance_m=distance)
for y in range(40,109,4):
 for z in (-.25,-1.,-2.5,-4.,-6.,-12.,-22.):
  for side in (-1,1):
   pair=[hit(t,float(y),z,side) for t in datasets]
   if all(pair):rows.append(dict(start=[0,float(y),z],end=[side*60,float(y),z],before=pair[0],after=pair[1]))
def rear(t,x,z):
 keep=(t[:,:,0].min(1)<=x)&(t[:,:,0].max(1)>=x)&(t[:,:,2].min(1)<=z)&(t[:,:,2].max(1)>=z);t=t[keep][:,:,[1,0,2]];a=t[:,1]-t[:,0];b=t[:,2]-t[:,0];den=a[:,1]*b[:,2]-a[:,2]*b[:,1];ok=abs(den)>1e-12;t=t[ok];a=a[ok];b=b[ok];den=den[ok];dx=x-t[:,0,1];dz=z-t[:,0,2];u=(dx*b[:,2]-dz*b[:,1])/den;v=(a[:,1]*dz-a[:,2]*dx)/den;y=t[:,0,0]+u*a[:,0]+v*b[:,0];ok=(u>=-1e-8)&(v>=-1e-8)&(u+v<=1+1e-8)&(y>30)&(y<150)
 if not np.any(ok):return None
 yy=float(y[ok].max());return dict(position_m=[x,yy,z],distance_m=150-yy)
for x in [-34,-26,-18,-14,14,18,26,34]:
 for z in [-.81,-2.,-4.,-6.,-8.]:
  pair=[rear(t,x,z) for t in datasets]
  if all(pair):rows.append(dict(start=[x,150,z],end=[x,30,z],before=pair[0],after=pair[1],axis='Y'))
assert rows;assert all(r['after']['distance_m']>=11 for r in rows if r['start'][2]>=-6 and r.get('axis')!='Y'), 'Central22m route narrowed'
record=dict(result='PASSAGE_SLOPE_SOURCE_RAYS',rays=rows,count=len(rows),minimum_gain_m=min(r['after']['distance_m']-r['before']['distance_m'] for r in rows),maximum_gain_m=max(r['after']['distance_m']-r['before']['distance_m'] for r in rows),scope='Exact exported triangle intersections, not a full aircraft sweep or self-intersection proof.');(H/'source-probes.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps({k:v for k,v in record.items() if k!='rays'}))
