"""Encode numeric distance to measured lagoon water; this is shader data, not artwork."""
from pathlib import Path
import json,hashlib
import numpy as np
from PIL import Image
H=Path(__file__).parent
rows=sum([json.loads((H/('coast-%03d.json'%i)).read_text()) for i in (0,32,64,96)],[])
assert len(rows)==16384 and len({(r['x'],r['y']) for r in rows})==16384
xy=np.array([r['local_m'] for r in rows]);water=[]
for r in rows:
 h=r['hit'];x,y=r['local_m']
 # Restrict receivers to the inner lagoon, excluding ocean across the cliff wall.
 wet=h['blocking_hit'] and h['impact_point_cm'][2]<-10
 inside=(x/86)**2+((y-161.16)/82)**2<1 and y>90
 water.append(wet and inside)
wetxy=xy[np.array(water)];assert len(wetxy)>2000
distance=np.empty(len(rows))
for first in range(0,len(rows),128):
 distance[first:first+128]=np.sqrt(((xy[first:first+128,None,:]-wetxy[None,:,:])**2).sum(axis=2).min(axis=1))
assert np.all(distance[np.array(water)]==0)
field=np.clip(distance/32,0,1).reshape(128,128);encoded=np.round(field*255).astype(np.uint8)
p=H/'T_LagoonWaterDistance01.png';assert not p.exists();Image.fromarray(encoded).save(p)
controls=[]
for point in [(0,160),(0,210),(0,232),(-28,237),(-70,180),(70,180)]:
 i=np.argmin(((xy-np.array(point))**2).sum(axis=1));controls.append(dict(requested_local_m=point,sampled_local_m=xy[i].tolist(),distance_m=float(distance[i])))
r=dict(result='NATIVE_COAST_DISTANCE_FIELD_ENCODED',rays=16384,water_samples=len(wetxy),grid_size=[128,128],local_min_m=[-120,45],local_extent_m=[240,230],distance_range_m=[0,32],encoding='linear R8, distance_m=R*32; bilinear clamp; y increases down image',controls=controls,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),limitations='Top-down main-terrain samples, finite grid, restricted inner lagoon; approximation to horizontal separation, not physical reflected-light transport. Rebuild if terrain or water elevation changes.')
(H/'field.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
