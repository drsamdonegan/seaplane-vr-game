"""Retain the measured combined atlas except independently recomputed recess pixels."""
from pathlib import Path
import numpy as np,json,runpy,hashlib
H=Path(__file__).parent;R=H.parents[3];C=H.with_name('coast-column-v001');q=json.loads((R/'scripts/game/new_island_water_shore.json').read_text());size=q['size'];bounds=np.asarray(q['bounds_local_cm'])
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
old=np.load(C/'depth-atlas.npz');cmp=np.load(H/'atlas-comparison.npz');yy,xx=np.nonzero(cmp['changed']);xy=bounds[0]+(np.column_stack([xx,yy])+.5)*(bounds[1]-bounds[0])/size;other=np.full(len(xx),q['uncovered_depth_cm'],float)
for folder in ('bed-apron-v001','coast-fracture-v001'):
 d=np.load(H.with_name(folder)/'native-expectations.npz');tri=d['vertices_cm'][d['triangles']];take=np.all(tri[:,:,:2].max(1)>=xy.min(0),axis=1)&np.all(tri[:,:,:2].min(1)<=xy.max(0),axis=1)
 for t in tri[take]:
  a=t[1,:2]-t[0,:2];b=t[2,:2]-t[0,:2];den=a[0]*b[1]-a[1]*b[0]
  if abs(den)<1e-9:continue
  delta=xy-t[0,:2];u=(delta[:,0]*b[1]-delta[:,1]*b[0])/den;v=(a[0]*delta[:,1]-a[1]*delta[:,0])/den;z=t[0,2]+u*(t[1,2]-t[0,2])+v*(t[2,2]-t[0,2]);inside=(u>=-1e-8)&(v>=-1e-8)&(u+v<=1+1e-8);other=np.minimum(other,np.where(inside,np.clip(-z,0,q['maximum_depth_cm']),q['uncovered_depth_cm']))
before=np.minimum(cmp['before'][yy,xx],other);after=np.minimum(cmp['after'][yy,xx],other);error=abs(old['depth_cm'][yy,xx]-before)
report=dict(result='SHALLOW_CORNER_ATLAS_GUARD',pixels=len(xx),maximum_prior_reconstruction_error_cm=float(error.max()),error_quantiles_cm=np.quantile(error,[0,.5,.9,.99,1]).tolist(),actual_changed_combined_pixels=int((abs(after-before)>.001).sum()),mismatches=[dict(pixel=[int(xx[i]),int(yy[i])],xy_cm=xy[i].tolist(),prior=float(old['depth_cm'][yy[i],xx[i]]),reconstructed=float(before[i]),after=float(after[i]),main_before=float(cmp['before'][yy[i],xx[i]]),other=float(other[i])) for i in np.flatnonzero(error>=.05)])
(H/'atlas-guard.json').write_text(json.dumps(report,indent=2));print(json.dumps(report));assert error.max()<.05,'Prior combined depth must agree before replacing any pixels'
depth=old['depth_cm'].copy();depth[yy,xx]=after;filtered=runpy.run_path(str(R/'scripts/game/prepare_new_island_water_depth.py'))['filtered_depth'](depth,q['filter_sigma_pixels']);encoded=np.rint(np.sqrt(filtered/q['maximum_depth_cm'])*255).astype(np.uint8)
image=H/'T_ArchFooting01_Bathymetry.png';assert not image.exists();runpy.run_path(str(H.with_name('shoreline-form-v001')/'prepare-atlas.py'))['png'](image,encoded);np.savez_compressed(H/'depth-atlas.npz',depth_cm=depth,filtered_depth_cm=filtered,coverage=old['coverage'])
report.update(result='SHALLOW_CORNER_COMBINED_ATLAS_SAVED',source_sha256=json.loads((H/'source-manifest.json').read_text())['sha256'],prior_arrays_sha256=sha(C/'depth-atlas.npz'),image_sha256=sha(image),arrays_sha256=sha(H/'depth-atlas.npz'),encoded_changed_pixels=int((encoded!=np.rint(np.sqrt(old['filtered_depth_cm']/q['maximum_depth_cm'])*255).astype(np.uint8)).sum()),scope='Only changed terrain pixels recomputed against unchanged apron and shelf; existing finite filter reused. Raw data outside changed pixel mask exact.')
(H/'atlas-manifest.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))
