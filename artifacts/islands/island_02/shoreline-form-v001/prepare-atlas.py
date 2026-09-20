"""Numerical optical-depth data: update only pixels affected by this beach regrade."""
from pathlib import Path
import json,hashlib,runpy,time,zlib,struct
import numpy as np
H=Path(__file__).parent;R=Path('C:/Users/User/Desktop/seaplane-vr-game');P=H;OLD=H.with_name('shelf-transition-v001')
def sha(p):
 with p.open('rb') as s:return hashlib.file_digest(s,'sha256').hexdigest()
def write(name,r):(H/name).write_text(json.dumps(r,indent=2)+'\n')
def png(path,data):
 def chunk(kind,data):return struct.pack('!I',len(data))+kind+data+struct.pack('!I',zlib.crc32(kind+data)&0xffffffff)
 raw=b''.join(b'\0'+row.tobytes() for row in data)
 path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('!2I5B',data.shape[1],data.shape[0],8,0,0,0,0))+chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b''))
def main():
 started=time.monotonic();q=json.loads((R/'scripts/game/new_island_water_shore.json').read_text());s=json.loads((OLD/'atlas-manifest.json').read_text());assert sha(OLD/'depth-atlas.npz')==s['arrays_sha256'];assert sha(OLD/'T_ShelfFairing01_Bathymetry.png')==s['image_sha256']
 m=json.loads((H/'source-manifest.json').read_text());pr=json.loads((H/'proposal-review.json').read_text());assert sha(H/'proposal.npz')==pr['proposal_sha256'];assert sha(Path(m['source']))==m['sha256'];d=np.load(P/'terrain-before.npz');p=np.load(H/'proposal.npz');f=d['faces'];size=q['size'];bounds=np.asarray(q['bounds_local_cm'],float)
 # Only raster the changed-face XY footprint. Include all overlapping triangles to avoid selecting hidden surfaces.
 tri=d['vertices'][f[p['affected_faces']]]*np.array([100,-100,100]);xylo=tri[:,:,:2].min((0,1));xyhi=tri[:,:,:2].max((0,1));records=[];arrays=[]
 for name,v in [('before',d['vertices']),('after',p['vertices'])]:
  t=v[f]*np.array([100,-100,100]);sel=(t[:,:,2].min(1)<=500)&np.all(t[:,:,:2].max(1)>=xylo,axis=1)&np.all(t[:,:,:2].min(1)<=xyhi,axis=1);t=t[sel];z=np.full((size,size),-q['uncovered_depth_cm'],float)
  for tri in t:
   uv=(tri[:,:2]-bounds[0])/(bounds[1]-bounds[0])*size-.5;a=uv[1]-uv[0];b=uv[2]-uv[0];den=a[0]*b[1]-a[1]*b[0]
   if abs(den)<1e-9:continue
   low=np.maximum(0,np.ceil(uv.min(0)).astype(int));high=np.minimum(size-1,np.floor(uv.max(0)).astype(int))
   if np.any(low>high):continue
   x,y=np.meshgrid(np.arange(low[0],high[0]+1),np.arange(low[1],high[1]+1));dx=x-uv[0,0];dy=y-uv[0,1];u=(dx*b[1]-dy*b[0])/den;w=(a[0]*dy-a[1]*dx)/den;height=tri[0,2]+u*(tri[1,2]-tri[0,2])+w*(tri[2,2]-tri[0,2]);inside=(u>=-1e-8)&(w>=-1e-8)&(u+w<=1+1e-8)&(height<=500);region=z[low[1]:high[1]+1,low[0]:high[0]+1];np.maximum(region,np.where(inside,height,-np.inf),out=region)
  arrays.append(z);records.append(dict(name=name,rasterized_triangles=len(t)))
 before,after=arrays;assert np.min(after-before)>-17 and np.max(after-before)<47
 changed=abs(after-before)>.001;assert changed.any();assert np.all(after[changed]>-700)
 old=np.load(OLD/'depth-atlas.npz');depth=old['depth_cm'].copy();depth[changed]=np.clip(-after[changed],0,q['maximum_depth_cm']);filter_depth=runpy.run_path(str(R/'scripts/game/prepare_new_island_water_depth.py'))['filtered_depth'];filtered=filter_depth(depth,q['filter_sigma_pixels']);encoded=np.rint(np.sqrt(filtered/q['maximum_depth_cm'])*255).astype(np.uint8);prior_encoded=np.rint(np.sqrt(old['filtered_depth_cm']/q['maximum_depth_cm'])*255).astype(np.uint8)
 path=H/'T_ShorelineForm01_Bathymetry.png';assert not path.exists();png(path,encoded);np.savez_compressed(H/'depth-atlas.npz',depth_cm=depth,filtered_depth_cm=filtered,coverage=old['coverage'],actual_before_cm=-before,actual_after_cm=-after,changed_geometry_pixels=changed,encoded=encoded)
 yy,xx=np.nonzero(encoded!=prior_encoded);xy=bounds[0]+(np.column_stack([xx,yy])+.5)*(bounds[1]-bounds[0])/size
 r=dict(result='SHORELINE_FORM1_OPTICAL_ATLAS_PREPARED',source_sha256=m['sha256'],prior_atlas_image_sha256=s['image_sha256'],prior_atlas_arrays_sha256=s['arrays_sha256'],image_sha256=sha(path),arrays_sha256=sha(H/'depth-atlas.npz'),size=size,bounds_local_cm=bounds.tolist(),encoding='linear R8 sqrt(depth_cm/5000)',filter_sigma_pixels=q['filter_sigma_pixels'],raster=records,changed_geometry_pixels=int(changed.sum()),changed_encoded_pixels=len(xx),changed_encoded_bounds_local_m=[(xy.min(0)/100).tolist(),(xy.max(0)/100).tolist()],newly_dry_samples=int(((before<0)&(after>=0)&changed).sum()),old_atlas_vs_current_bed_error_cm_quantiles=np.quantile(abs(old['depth_cm'][changed]-np.clip(-before[changed],0,q['maximum_depth_cm'])),[0,.5,.9,.99,1]).tolist(),elapsed=time.monotonic()-started,scope='Only actual regrade pixels replaced in retained local atlas, then inherited finite filter. Surface cast ceiling Z5 excludes cliff roofs; newly dry shore encodes zero depth. All other raw atlas pixels exact. Home atlas, waves and physics untouched; native binding/review remain.');write('atlas-manifest.json',r);print(json.dumps(r,indent=2))
if __name__=='__main__':main()
