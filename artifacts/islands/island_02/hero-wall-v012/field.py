"""Complete connected rear face: unequal beds and bounded terminating fractures."""
from pathlib import Path
import bpy,bmesh,numpy as np,math,json,hashlib
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game')
OUT=ROOT/'artifacts/islands/island_02/hero-wall-v012'
CONFIG=json.loads((OUT/'hero-config.json').read_text())
def smooth(a,b,x):
 t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def window(x,a,b,feather):return smooth(a,a+feather,x)*(1-smooth(b-feather,b,x))
def relief(u,z):
 q=CONFIG;warp=np.interp(u,q['lateral_knots_m'],q['bedding_warp_m']);strat_z=z
 out=np.zeros_like(u)
 for bed in q['beds']:
  t=(strat_z-bed['bottom_m'])/(bed['top_m']-bed['bottom_m']);valid=(t>=0)&(t<1)
  offset=np.interp(u,q['lateral_knots_m'],bed['lateral_offset_m'])
  exposure=np.zeros_like(u)
  for a,b,gain in bed['outcrops']:exposure=np.maximum(exposure,gain*window(u,a,b,bed['outcrop_feather_m']))
  out+=valid*exposure*(bed['relief_m']*np.interp(t,q['profile_fraction'],bed['profile'])+offset*np.sin(np.clip(t,0,1)*np.pi))
 for crack in q['fractures']:
  lo,hi=crack['z_m'];t=np.clip((z-lo)/(hi-lo),0,1);centre=crack['u_m']+crack['drift_m']*(t-.5)+q['fracture_edge_gain']*grain(u,z)
  # A narrow tapered wedge ends within the bed stack instead of traversing the full face.
  wedge=np.maximum(0,1-abs(u-centre)/crack['width_m'])
  out+=crack['depth_m']*wedge*window(z,lo,hi,.9)
 for mass in q['macro_panels']:
  a,b=mass['u_m'];lo,hi=mass['z_m'];v=np.clip((z-lo)/(hi-lo),0,1);x=u-mass['drift_m']*(v-.5)
  mask=mass_mask(mass,u,z)
  facet=mass['face_slope_m']*(2*np.clip((x-a)/(b-a),0,1)-1)
  out-=mask*(mass['outset_m']+facet)
 return out


GRAIN=np.load(OUT/'relief-crop.npz')
def grain(u,z):
 a=GRAIN['fine_radius_m'];scale=CONFIG['grain_scale'];width=float(np.ptp(GRAIN['u_m']))*scale*.5;height=float(np.ptp(GRAIN['z_m']))*scale*.5
 ix=np.floor(u/width).astype(int);iz=np.floor(z/height).astype(int);value=np.zeros_like(u);weight=np.zeros_like(u)
 for dx in (0,1):
  for dz in (0,1):
   cx=ix+dx;cz=iz+dz;fx=(u-cx*width)/width;fz=(z-cz*height)/height;w=(1-abs(fx))*(1-abs(fz))
   code=np.mod(cx*15427+cz*31337,65521);px=(fx*np.where(code%2==0,1,-1)+1)*.5;py=(fz*np.where(code%3==0,-1,1)+1)*.5
   x=np.clip(px*(a.shape[1]-1),0,a.shape[1]-1.00001);y=np.clip(py*(a.shape[0]-1),0,a.shape[0]-1.00001);i=x.astype(int);j=y.astype(int);x-=i;y-=j
   sample=a[j,i]*(1-x)*(1-y)+a[j,i+1]*x*(1-y)+a[j+1,i]*(1-x)*y+a[j+1,i+1]*x*y
   value+=w*sample;weight+=w
 return value/np.maximum(weight,1e-8)*scale*CONFIG['grain_gain']
def bed_samples(count):
 lo,hi=CONFIG['sample_z_range_m'];samples={lo,hi}
 for bed in CONFIG['beds']:
  for t in CONFIG['profile_fraction']:
   z=bed['bottom_m']+t*(bed['top_m']-bed['bottom_m'])
   if lo<z<hi:samples.add(round(z,8))
 values=sorted(samples)
 while len(values)<count:
  widths=np.diff(values);i=int(np.argmax(widths));values.insert(i+1,(values[i]+values[i+1])*.5)
 assert len(values)==count,(len(values),count)
 return np.array(values)


def edge_height(u,reference_z):
 shift=np.zeros_like(u)
 for bed in CONFIG['beds']:
  lo,hi=bed['bottom_m'],bed['top_m'];t=(reference_z-lo)/(hi-lo);valid=(t>=0)&(t<1)
  widths={b['bottom_m']:b['top_m']-b['bottom_m'] for b in CONFIG['beds']}
  low_limit=.2*min([b['top_m']-b['bottom_m'] for b in CONFIG['beds'] if b['bottom_m']==lo or b['top_m']==lo])
  high_limit=.2*min([b['top_m']-b['bottom_m'] for b in CONFIG['beds'] if b['bottom_m']==hi or b['top_m']==hi])
  low=np.clip(grain(u,np.full_like(u,lo))*CONFIG['edge_height_grain_gain'],-low_limit,low_limit);high=np.clip(grain(u,np.full_like(u,hi))*CONFIG['edge_height_grain_gain'],-high_limit,high_limit)
  shift+=valid*((1-t)*low+t*high)
 return shift

def mass_mask(mass,u,z):
 a,b=mass['u_m'];lo,hi=mass['z_m'];v=np.clip((z-lo)/(hi-lo),0,1);x=u-mass['drift_m']*(v-.5)
 return window(x,a,b,mass['side_feather_m'])*smooth(lo,lo+mass['bottom_feather_m'],z)*(1-smooth(hi-mass['top_feather_m'],hi,z))

def surface_grain(u,z):
 multiplier=np.ones_like(u)
 for mass in CONFIG['macro_panels']:
  multiplier=np.minimum(multiplier,1-(1-mass['fresh_face_grain'])*mass_mask(mass,u,z))
 return grain(u,z)*multiplier
