"""Update the current atlas from actual regraded terrain; retain coastal/apron coverage."""
from pathlib import Path
import json,hashlib,runpy,time
import numpy as np
H=Path(__file__).parent;P=H.with_name('beach-remesh-v001');OLD=H.with_name('coast-column-v001');R=H.parents[3]
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
started=time.monotonic();q=read(R/'scripts/game/new_island_water_shore.json');oldmeta=read(OLD/'atlas-manifest.json');assert sha(OLD/'depth-atlas.npz')==oldmeta['arrays_sha256'];assert sha(OLD/'T_CoastShelf03_Bathymetry.png')==oldmeta['image_sha256']
d=np.load(P/'terrain-before.npz');p=np.load(P/'proposal.npz');review=read(P/'assembly-review.json');assert sha(P/'proposal.npz')==review['proposal_sha256'];source=read(P/'source-manifest.json');assert sha(Path(source['source']))==source['sha256'];f=d['faces'];size=q['size'];bounds=np.array(q['bounds_local_cm'],float)
tri=p['vertices'][p['faces'][p['affected_faces']]]*np.array([100,-100,100]);lo=tri[:,:,:2].min((0,1));hi=tri[:,:,:2].max((0,1));extra=[];inputs=[]
for folder,manifest in [('coast-fracture-v001','source-manifest.json'),('bed-apron-v001','source-manifest.json')]:
 directory=H.with_name(folder);m=read(directory/manifest);path=directory/'native-expectations.npz';assert sha(path)==m['expectations_sha256'];a=np.load(path);t=a['vertices_cm'][a['triangles']].astype(float);selected=np.all(t[:,:,:2].max(1)>=lo,axis=1)&np.all(t[:,:,:2].min(1)<=hi,axis=1);extra.append(t[selected]);inputs.append(dict(file=str(path),sha256=sha(path),overlapping_triangles=int(selected.sum())))
def raster(t):
 z=np.full((size,size),-q['uncovered_depth_cm'],float)
 for tri in t:
  uv=(tri[:,:2]-bounds[0])/(bounds[1]-bounds[0])*size-.5;a=uv[1]-uv[0];b=uv[2]-uv[0];den=a[0]*b[1]-a[1]*b[0]
  if abs(den)<1e-9:continue
  low=np.maximum(0,np.ceil(uv.min(0)).astype(int));high=np.minimum(size-1,np.floor(uv.max(0)).astype(int))
  if np.any(low>high):continue
  x,y=np.meshgrid(np.arange(low[0],high[0]+1),np.arange(low[1],high[1]+1));dx=x-uv[0,0];dy=y-uv[0,1];u=(dx*b[1]-dy*b[0])/den;w=(a[0]*dy-a[1]*dx)/den;height=tri[0,2]+u*(tri[1,2]-tri[0,2])+w*(tri[2,2]-tri[0,2]);inside=(u>=-1e-8)&(w>=-1e-8)&(u+w<=1+1e-8)&(height<=500);region=z[low[1]:high[1]+1,low[0]:high[0]+1];np.maximum(region,np.where(inside,height,-np.inf),out=region)
 return z
other=raster(np.concatenate(extra));arrays=[];counts=[]
for vertices,face_array in ((d['vertices'],d['faces']),(p['vertices'],p['faces'])):
 t=vertices[face_array]*np.array([100,-100,100]);selected=(t[:,:,2].min(1)<=500)&np.all(t[:,:,:2].max(1)>=lo,axis=1)&np.all(t[:,:,:2].min(1)<=hi,axis=1);t=t[selected];arrays.append(np.maximum(raster(t),other));counts.append(len(t))
before,after=arrays;patch=np.load(P/'patch-proposal.npz');delta=patch['vertices'][:,2]-patch['original_vertices'][:,2];assert (after-before).min()>=float(delta.min())*100-.01 and (after-before).max()<=float(delta.max())*100+.01
changed=abs(after-before)>.001;assert changed.any();old=np.load(OLD/'depth-atlas.npz');depth=old['depth_cm'].copy();depth[changed]=np.clip(-after[changed],0,q['maximum_depth_cm']);assert np.array_equal(depth[~changed],old['depth_cm'][~changed])
filtered=runpy.run_path(str(R/'scripts/game/prepare_new_island_water_depth.py'))['filtered_depth'](depth,q['filter_sigma_pixels']);encoded=np.rint(np.sqrt(filtered/q['maximum_depth_cm'])*255).astype(np.uint8);prior=np.rint(np.sqrt(old['filtered_depth_cm']/q['maximum_depth_cm'])*255).astype(np.uint8)
path=H/'T_BeachRemesh01_Bathymetry.png';assert not path.exists();runpy.run_path(str(H.with_name('shoreline-form-v001')/'prepare-atlas.py'))['png'](path,encoded);np.savez_compressed(H/'depth-atlas.npz',depth_cm=depth,filtered_depth_cm=filtered,coverage=old['coverage'],actual_before_cm=-before,actual_after_cm=-after,changed_geometry_pixels=changed,encoded=encoded)
r=dict(result='REMESH_ATLAS_PREPARED',source_sha256=source['sha256'],prior_arrays_sha256=oldmeta['arrays_sha256'],arrays_sha256=sha(H/'depth-atlas.npz'),image_sha256=sha(path),static_overlap_inputs=inputs,rasterized_terrain_triangles=counts,changed_geometry_pixels=int(changed.sum()),changed_encoded_pixels=int((encoded!=prior).sum()),maximum_raw_depth_change_cm=float(abs(depth-old['depth_cm']).max()),old_atlas_before_error_cm_quantiles=np.quantile(abs(old['depth_cm'][changed]-np.clip(-before[changed],0,q['maximum_depth_cm'])),[0,.5,.9,.99,1]).tolist(),unchanged_raw_pixels_exact=True,elapsed_seconds=time.monotonic()-started,scope='Current CoastColumn03 atlas, actual terrain plus overlapping fixed apron/coastal geometry, inherited finite filter and encoding. No shader/physics change.');(H/'atlas-manifest.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
