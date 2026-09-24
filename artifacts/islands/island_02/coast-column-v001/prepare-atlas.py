"""Derive optical depth only from the verified new apron triangle surface."""
from pathlib import Path
import json,numpy as np,runpy,hashlib
H=Path(__file__).parent;P=H.with_name('shoreline-form-v001');R=H.parents[3]
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
source=json.loads((H/'source-manifest.json').read_text());assert sha(H.with_name('coast-fracture-v001')/'native-expectations.npz')==source['expectations_sha256'];assert json.loads((H/'native-fidelity.json').read_text())['result']=='COAST_NATIVE_FIDELITY_PASS'
d=np.load(H.with_name('coast-fracture-v001')/'native-expectations.npz');old=np.load(H.with_name('bed-apron-v001')/'depth-atlas.npz');q=json.loads((R/'scripts/game/new_island_water_shore.json').read_text());size=q['size'];bounds=np.array(q['bounds_local_cm']);z=np.full((size,size),-float(q['uncovered_depth_cm']))
for tri in d['vertices_cm'][d['triangles']]:
 uv=(tri[:,:2]-bounds[0])/(bounds[1]-bounds[0])*size-.5;a=uv[1]-uv[0];b=uv[2]-uv[0];den=a[0]*b[1]-a[1]*b[0]
 if abs(den)<1e-9:continue
 lo=np.maximum(0,np.ceil(uv.min(0)).astype(int));hi=np.minimum(size-1,np.floor(uv.max(0)).astype(int))
 if np.any(lo>hi):continue
 x,y=np.meshgrid(np.arange(lo[0],hi[0]+1),np.arange(lo[1],hi[1]+1));dx=x-uv[0,0];dy=y-uv[0,1];u=(dx*b[1]-dy*b[0])/den;w=(a[0]*dy-a[1]*dx)/den;h=tri[0,2]+u*(tri[1,2]-tri[0,2])+w*(tri[2,2]-tri[0,2]);inside=(u>=-1e-8)&(w>=-1e-8)&(u+w<=1+1e-8);region=z[lo[1]:hi[1]+1,lo[0]:hi[0]+1];np.maximum(region,np.where(inside,h,-np.inf),out=region)
depth=np.minimum(old['depth_cm'],-z);changed=depth!=old['depth_cm'];coverage=old['coverage']|(z>-q['uncovered_depth_cm']);filtered=runpy.run_path(str(R/'scripts/game/prepare_new_island_water_depth.py'))['filtered_depth'](depth,q['filter_sigma_pixels']);encoded=np.rint(np.sqrt(filtered/q['maximum_depth_cm'])*255).astype(np.uint8)
path=H/'T_CoastShelf03_Bathymetry.png';assert not path.exists();runpy.run_path(str(P/'prepare-atlas.py'))['png'](path,encoded);np.savez_compressed(H/'depth-atlas.npz',depth_cm=depth,filtered_depth_cm=filtered,coverage=coverage,changed=changed)
r=dict(result='COAST_GEOMETRY_ATLAS_PREPARED',source_sha256=source['source_sha256'],arrays_sha256=sha(H/'depth-atlas.npz'),image_sha256=sha(path),changed_pixels=int(changed.sum()),old_arrays_sha256=sha(H.with_name('bed-apron-v001')/'depth-atlas.npz'),maximum_depth_change_cm=float((old['depth_cm']-depth).max()),scope='Minimum of old measured atlas and rasterized native-verified fractured shelf03; all unmodified raw pixels exact. No invented optical-only shallows.')
(H/'atlas-manifest.json').write_text(json.dumps(r,indent=2));print(r)
