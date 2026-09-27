"""Continuous monotonic height shaping, shared by visible and backing surfaces."""
from pathlib import Path
import json,numpy as np
H=Path(__file__).parent;C=json.loads((H/'config.json').read_text())
def smooth(t):
 t=np.clip(t,0,1);return t*t*(3-2*t)
def weight(v):
 r=np.linalg.norm((v[:,:2]-np.array(C['centre_world_m']))/np.array(C['radius_m']),axis=1)
 return 1-smooth((r-C['full_strength_radius'])/(1-C['full_strength_radius']))
def base_deform(v):
 out=v.copy();h=np.maximum(0,v[:,2]-C['fixed_below_m']);a=C['height_blend_m'];u=np.minimum(h/a,1)
 # Integral of smoothstep: derivative rises smoothly from zero to one.
 hinge=np.where(h<a,a*(u**3-.5*u**4),h-.5*a)
 out[:,2]-=C['upper_compression']*weight(v)*hinge
 return out
def deform(v):
 out=base_deform(v)
 # Two inherited almost-collinear facets need an affine map over their tiny
 # footprint. A common local Taylor field preserves their shape without a hole,
 # threshold relaxation, or isolated vertex movement at a mesh seam.
 for pocket in C.get('affine_pockets',[]):
  centre=np.array(pocket['centre_m']);d=v-centre;r=np.linalg.norm(d,axis=1);ids=np.flatnonzero(r<pocket['outer_m'])
  if not len(ids):continue
  c=base_deform(centre[None,:])[0,2];gradient=[]
  for axis in range(3):
   h=np.zeros(3);h[axis]=.001;gradient.append((base_deform((centre+h)[None,:])[0,2]-base_deform((centre-h)[None,:])[0,2])/.002)
  affine=c+d[ids]@np.array(gradient);w=1-smooth((r[ids]-pocket['inner_m'])/(pocket['outer_m']-pocket['inner_m']))
  out[ids,2]=out[ids,2]*(1-w)+affine*w
 return out
