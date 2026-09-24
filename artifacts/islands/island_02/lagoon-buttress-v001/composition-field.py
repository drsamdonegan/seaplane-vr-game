"""Named asymmetrical rock shoulders and terminating ledges; no tiling cells."""
import numpy as np

def make(q):
 def field(u,z):
  angle=np.degrees(u/q['chart_radius_m'])+q['chart_angle_deg'];value=np.zeros_like(u)
  for mass in q['buttresses']+q['recesses']:
   centre=np.radians(mass['angle']-q['chart_angle_deg'])*q['chart_radius_m']+np.interp(z,mass['z'],mass['bend'])
   # Unequal shoulders, bending with height; a broad face and narrower return.
   d=u-centre;width=np.where(d<0,mass['left_width'],mass['right_width'])
   edge=np.clip(1-abs(d)/width,0,1)
   left_exponent,right_exponent=q['shoulder_profile_exponents']
   shape=np.where(d<0,edge**left_exponent,edge**right_exponent)
   depth=np.interp(z,mass['z'],mass['depth'],left=0,right=0)
   value+=depth*shape
  for ledge in q['ledges']:
   centre=np.interp(angle,ledge['angle'],ledge['z']);depth=np.interp(angle,ledge['angle'],ledge['depth'],left=0,right=0)
   offset=z-centre;width=np.where(offset<0,ledge['below'],ledge['above'])
   profile=np.clip(1-abs(offset)/width,0,1)
   value+=depth*profile
  return value
 return field,dict(buttresses=q['buttresses'],recesses=q['recesses'],ledges=q['ledges'])
