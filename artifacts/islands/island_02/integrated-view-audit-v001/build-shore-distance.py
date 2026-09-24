"""Rasterize true point-to-segment distance; this is numeric data, not painted art."""
from pathlib import Path
import json,hashlib,numpy as np
from PIL import Image
H=Path(__file__).parent;source=H/'shore-segments.json';data=json.loads(source.read_text());n=2048;low=np.array([-25000.,-8000.]);size=50000.;cell=size/n;cap=600.
distance=np.full((n,n),cap,dtype=np.float32);segments=np.array([s for a in data['actors'] for s in a['segments']]);assert len(segments)==16881
for a,b in segments:
 minimum=np.floor((np.minimum(a,b)-cap-low)/cell-.5).astype(int);maximum=np.ceil((np.maximum(a,b)+cap-low)/cell-.5).astype(int)
 x0,y0=np.maximum(minimum,0);x1,y1=np.minimum(maximum,n-1)
 if x1<x0 or y1<y0:continue
 xs=low[0]+(np.arange(x0,x1+1)+.5)*cell;ys=low[1]+(np.arange(y0,y1+1)+.5)*cell
 x,y=np.meshgrid(xs,ys);v=b-a;t=np.clip(((x-a[0])*v[0]+(y-a[1])*v[1])/np.dot(v,v),0,1)
 d=np.hypot(x-a[0]-t*v[0],y-a[1]-t*v[1]);np.minimum(distance[y0:y1+1,x0:x1+1],d,out=distance[y0:y1+1,x0:x1+1])
encoded=np.rint(distance/cap*255).astype(np.uint8);path=H/'T_CoastWash02_Distance.png';Image.fromarray(encoded).save(path)
np.save(H/'shore-distance-cm.npy',distance)
error=float(np.abs(encoded.astype(float)/255*cap-distance).max());assert error<=cap/510+.001
mid=segments.mean(axis=1);idx=np.floor((mid-low)/cell).astype(int);assert (idx>=0).all() and (idx<n).all();near=distance[idx[:,1],idx[:,0]];assert near.max()<=cell/np.sqrt(2)+.001
r=dict(result='NATIVE_SHORE_DISTANCE_RASTERIZED',source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),texture_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),dimensions=[n,n],bounds_local_cm=[low.tolist(),(low+size).tolist()],maximum_encoded_distance_cm=cap,pixel_width_cm=cell,segments=len(segments),actors=len(data['actors']),maximum_quantization_error_cm=error,maximum_segment_midpoint_nearest_cell_distance_cm=float(near.max()),nonconstant_pixels=int((distance<cap).sum()),scope='Unsigned distance to actual native LOD0 z=0 intersections. No invented shoreline shapes; no geometry or collision edits. Discretization is24.414cm; distance quantization <=1.177cm. Not dynamic-wave or collision proof.')
(H/'shore-distance.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
code=(H/'coast-wash.hlsl').read_text();a=code.index('// Approximate distance');b=code.index('struct Field',a)
code=code[:a]+'''// Measured world-space shoreline, independent of scene depth or view angle.
float2 shoreUV=(q-float2(-25000,-8000))/50000;
float shoreDistance=Texture2DSampleLevel(Shore,FrothSampler,shoreUV,0).r*600;
float footprint=max(length(ddx(P.xy)),length(ddy(P.xy)));
float aa=clamp(footprint,2,35);
[branch] if(outer<=0 || shoreDistance>=400)return Old;
'''+code[b:];(H/'coast-wash02.hlsl').write_text(code)
