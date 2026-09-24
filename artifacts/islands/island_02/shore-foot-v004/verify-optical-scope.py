from pathlib import Path
import numpy as np,json
from PIL import Image
H=Path(__file__).parent;q=json.loads((H.with_name('shore-foot-v003')/'config.json').read_text());c=json.loads((H/'depth-optics/comparison.json').read_text());size=c['size'];bounds=np.array(c['bounds_local_cm'])/100
a=np.array(Image.open(H.with_name('shore-foot-v003')/'depth-optics/shorefoot-bathymetry.png'));b=np.array(Image.open(H/'depth-optics/shorefoot-bathymetry.png'));yy,xx=np.nonzero(a!=b);xy=bounds[0]+(np.column_stack([xx,yy])+.5)*(bounds[1]-bounds[0])/size;inside=np.zeros(len(xy),bool)
for patch in q['patches']:
    x0,_,_,x1=patch['x_fade_m'];y0,_,_,y1=patch['y_fade_m'];inside|=(xy[:,0]>=x0-3)&(xy[:,0]<=x1+3)&(xy[:,1]>=y0-3)&(xy[:,1]<=y1+3)
assert inside.all(),'Optical edits outside declared patch plus3m filter margin'
old=np.load(H.with_name('shore-foot-v003')/'depth-optics/shorefoot-depth.npz')['filtered_depth_cm'];new=np.load(H/'depth-optics/shorefoot-depth.npz')['filtered_depth_cm'];iy,ix=np.unravel_index(abs(new-old).argmax(),new.shape)
r=dict(result='SHORE4_OPTICAL_CHANGES_LOCAL_TO_AUTHORED_PATCHES',changed_R8_pixels=len(xy),changed_bounds_native_m=[xy.min(0).tolist(),xy.max(0).tolist()],all_changed_pixels_within_patches_plus3m=True,largest_depth_transition=dict(native_xy_m=(bounds[0]+np.array([ix+.5,iy+.5])*(bounds[1]-bounds[0])/size).tolist(),before_cm=float(old[iy,ix]),after_cm=float(new[iy,ix])),scope='Pixel scope and source raster evidence; source discontinuities can cause large local sampled depth changes. Not a native gameplay or visual approval.')
(H/'depth-optics/scope-review.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
