"""Rasterize all five freshly exported current home beds; no artistic paint or old atlas reuse."""
from pathlib import Path
import json,gzip,hashlib
import numpy as np
from scipy.ndimage import gaussian_filter
from PIL import Image
H=Path(__file__).parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 graph=json.loads((H/'graphs-before.json').read_text())['GEN_Sea']['graph'];node=next(n for n in graph['nodes'] if n['node'].endswith(':MaterialExpressionCustom_15'))
 assert node['properties']['code']=='return (P.xy-float2(-30000.0,-39250.0))/float2(60000.0,57000.0);'
 size=1024;bounds=np.array([[-30000.,-39250.],[30000.,17750.]]);z=np.full((size,size),-4500.);coverage=np.zeros(z.shape,bool);sources=[]
 for name in ['Beach','DeepSeabed','EntranceSeabed','LagoonFloor','OuterShelf']:
  p=H/('NavRuntime_SM_NAV_'+name+'-geometry.json.gz');data=json.loads(gzip.decompress(p.read_bytes()));sources.append(dict(file=p.name,sha256=sha(p),mesh=data['metadata']['mesh']))
  for s in data['sections']:
   t=np.asarray(s['vertices_cm'])[np.asarray(s['triangles']).reshape(-1,3)];xy=(t[:,:,:2]-bounds[0])/(bounds[1]-bounds[0])*size-.5
   for v,q in zip(t,xy):
    low=np.maximum(0,np.ceil(q.min(0)).astype(int));high=np.minimum(size-1,np.floor(q.max(0)).astype(int))
    if np.any(low>high):continue
    x,y=np.meshgrid(np.arange(low[0],high[0]+1),np.arange(low[1],high[1]+1));a=q[1]-q[0];b=q[2]-q[0];den=a[0]*b[1]-a[1]*b[0]
    if abs(den)<1e-9:continue
    dx=x-q[0,0];dy=y-q[0,1];u=(dx*b[1]-dy*b[0])/den;w=(a[0]*dy-a[1]*dx)/den;inside=(u>=-1e-8)&(w>=-1e-8)&(u+w<=1+1e-8);height=v[0,2]+u*(v[1,2]-v[0,2])+w*(v[2,2]-v[0,2]);region=z[low[1]:high[1]+1,low[0]:high[0]+1];np.maximum(region,np.where(inside,height,-np.inf),out=region);coverage[low[1]:high[1]+1,low[0]:high[0]+1]|=inside
  print('Rasterized',name,flush=True)
 depth=np.clip(-z,0,5000);filtered=gaussian_filter(depth,1.,mode='nearest');encoded=np.rint(np.sqrt(filtered/5000)*255).astype(np.uint8);out=H/'T_HomeBathymetry01.png';assert not out.exists();Image.fromarray(encoded).save(out)
 np.savez_compressed(H/'current-depth.npz',depth_cm=depth,filtered_depth_cm=filtered,coverage=coverage)
 probes=[]
 for x,y in [(0,12000),(0,14000),(0,15000),(0,16000),(4000,14000),(-2000,14000),(0,17500),(7000,14000)]:
  px,py=((np.array([x,y])-bounds[0])/(bounds[1]-bounds[0])*size).astype(int);probes.append(dict(xy_cm=[x,y],depth_cm=float(depth[py,px]),encoded_depth_cm=float((encoded[py,px]/255)**2*5000),covered=bool(coverage[py,px])))
 assert all(p['covered'] for p in probes) and all(p['depth_cm']<2000 for p in probes)
 result=dict(result='CURRENT_FIVE_BED_DEPTH_ATLAS_AUTHORED',sources=sources,image=out.name,image_sha256=sha(out),size=size,bounds_cm=bounds.tolist(),encoding='Linear R8; depth_cm = R*R*5000',filter_sigma_pixels=1.,coverage_fraction=float(coverage.mean()),probes=probes,scope='Current home world geometry including repaired entrance; unchanged UV bounds and decode; shader appearance not accepted until native review')
 (H/'atlas-manifest.json').write_text(json.dumps(result,indent=2));print(json.dumps(result))
if __name__=='__main__':main()
