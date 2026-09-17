"""Coupled stratigraphic target surface; replaces, rather than adds to, old relief."""
import numpy as np

def smooth(a,b,x):
 t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)

def basis(y,z):
 a=(y-188)/30;b=(z-22)/20
 return np.c_[np.ones(len(a)),a,b,a*a,a*b,b*b,a*a*a,a*a*b,a*b*b,b*b*b]

def noise(y,z,seed):
 iy=np.floor(y);iz=np.floor(z);u=y-iy;v=z-iz;u=u*u*(3-2*u);v=v*v*(3-2*v)
 def h(a,b):return np.mod(np.sin(a*127.1+b*311.7+seed*71.23)*43758.5453,1)*2-1
 return ((1-u)*h(iy,iz)+u*h(iy+1,iz))*(1-v)+((1-u)*h(iy,iz+1)+u*h(iy+1,iz+1))*v

def field(q,v,variant='weathered'):
 x=v[:,0];y=-v[:,1];z=v[:,2]
 # Depositional curvature is shared by every bed; smaller differential warps
 # vary their thickness and ledge direction without disconnecting the surface.
 s=z+.026*(y-188)+.30*np.sin((y-169)*.21)+.11*np.sin(y*.71)+.13*noise(y/4,z/9,17)
 beds=q['beds'];edges=np.array([b['lower'] for b in beds]+[beds[-1]['upper']]);ids=np.clip(np.searchsorted(edges,s)-1,0,len(beds)-1)
 lo=edges[ids];hi=edges[ids+1];t=np.clip((s-lo)/(hi-lo),0,1)
 front=np.array([b['front'] for b in beds]);lean=np.array([b['lean'] for b in beds]);shoulder=np.array([b['lower_shoulder'] for b in beds]);end=np.array([b['upper_shoulder'] for b in beds]);erosion=np.array([b['erosion'] for b in beds]);phase=np.array([b['phase'] for b in beds])
 # Adjacent courses meet continuously. Their boundary depth can protrude or
 # recess; there is deliberately no dark groove or extrusion on every course.
 boundary=(front+np.roll(front,1))*.5
 a=shoulder[ids];b=end[ids];p=phase[ids]
 lower=boundary[ids]+.08*noise(y/5,ids.astype(float),22)
 upper=boundary[np.minimum(ids+1,len(beds)-1)]+.08*noise(y/5,ids.astype(float)+1,22)
 mid=front[ids]+lean[ids]*(t-.5)+.12*noise(y/7,ids.astype(float)/3,31)
 relief=np.where(t<a,lower+(mid-lower)*np.clip(t/a,0,1),np.where(t>b,mid+(upper-mid)*np.clip((t-b)/(1-b),0,1),mid))
 # Broad fractured masses cross several beds; the beds retain their own profile.
 relief+=.27*noise((y+.17*z)/6,z/6,7)+.14*noise(y/3,z/4,8)
 if variant=='weathered':
  # Differential erosion follows the softer lower shoulders and finite joints.
  worn=smooth(-.38,.38,noise(y/2.3,ids.astype(float)/2,61))
  relief+=.35*erosion[ids]*worn*np.exp(-((t-.16-.06*np.sin(y*.56+p))/.19)**2)
  relief+=.045*noise(y/.85,z/.52,10)+.010*noise(y/.26,z/.24,11)
  rng=np.random.default_rng(q['seed']+15)
  for j in range(58):
   cy=float(rng.uniform(167,218));cz=float(rng.uniform(5,39));length=float(rng.uniform(2.3,8));slope=float(rng.uniform(-.33,.33));width=float(rng.uniform(.09,.25));depth=float(rng.uniform(.16,.48))
   dz=z-cz;d=y-cy-slope*dz-.12*np.sin(dz*1.7+j)
   relief+=depth*(1-smooth(width*.12,width,abs(d)))*(1-smooth(length*.28,length*.5,abs(dz)))
 target=basis(y,z)@np.array(q['macro_coefficients'])+relief*q['bed_depth_scale']-.15
 s=q['support'];low=168.1+.55*np.sin(z*.24+.8);high=s['y'][1]-.55*np.sin(z*.29)
 zlow=s['z'][0]+.30*np.sin(y*.19);zhigh=s['z'][1]+.40*np.sin(y*.17+.8)
 weight=smooth(0,s['y_fade'],y-low)*(1-smooth(-s['y_fade'],0,y-high))*smooth(0,s['z_fade'],z-zlow)*(1-smooth(-s['z_fade'],0,z-zhigh))*(1-smooth(*s['x'],x))
 return (target-x)*weight*q['replacement_strength']
