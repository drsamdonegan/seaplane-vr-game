"""Continuous bed profiles with finite ledge runouts, retaining shared macro backing."""
import numpy as np,runpy
from pathlib import Path
BASE=runpy.run_path(str(Path(__file__).with_name('config.json').parent.with_name('cliff-cage-v045')/'surface-field.py'))
smooth=BASE['smooth'];noise=BASE['noise'];basis=BASE['basis']

def angular(y,z,seed):
 """Continuous triangle-interpolated value field, with finite planar facets."""
 iy=np.floor(y);iz=np.floor(z);u=y-iy;v=z-iz
 def h(a,b):return np.mod(np.sin(a*127.1+b*311.7+seed*71.23)*43758.5453,1)*2-1
 a=h(iy,iz);b=h(iy+1,iz);c=h(iy,iz+1);d=h(iy+1,iz+1)
 return np.where(u+v<=1,a+(b-a)*u+(c-a)*v,d+(c-d)*(1-u)+(b-d)*(1-v))
def field(q,v,variant='fractured'):
 if variant=='shallow':
  prior=dict(q);prior['bed_depth_scale']=q['profile46']['shallow_depth_scale'];return BASE['field'](prior,v,'weathered')
 assert variant in ['runout','fractured'];settings=q['profile46'];x=v[:,0];y=-v[:,1];z=v[:,2];s=z+.026*(y-188)+.30*np.sin((y-169)*.21)+.11*np.sin(y*.71)+.13*noise(y/4,z/9,17);beds=q['beds'];edges=np.array([b['lower'] for b in beds]+[beds[-1]['upper']]);ids=np.clip(np.searchsorted(edges,s)-1,0,len(beds)-1);t=np.clip((s-edges[ids])/(edges[ids+1]-edges[ids]),0,1);front=np.array([b['front'] for b in beds]);lean=np.array([b['lean'] for b in beds]);shoulder=np.array([b['lower_shoulder'] for b in beds]);end=np.array([b['upper_shoulder'] for b in beds]);erosion=np.array([b['erosion'] for b in beds]);phase=np.array([b['phase'] for b in beds])
 def gate(k):return smooth(*settings['runout_limits'],noise(y/settings['runout_wavelength_m']+.37*k,k*.79,72))
 def course(k):
  k=np.clip(k,0,len(beds)-1);value=settings['front_scale']*front[k]+.12*noise(y/7,k.astype(float)/3,31)
  if variant=='fractured':value+=.28*angular(y/1.9+.23*k,k*.83,91)
  return value*gate(k)
 lower=(course(ids-1)+course(ids))*.5+.035*noise(y/5,ids.astype(float),22);upper=(course(ids)+course(ids+1))*.5+.035*noise(y/5,ids.astype(float)+1,22);mid=course(ids)+settings['front_scale']*lean[ids]*(t-.5)*gate(ids);a=shoulder[ids];b=end[ids];relief=np.where(t<a,lower+(mid-lower)*np.clip(t/a,0,1),np.where(t>b,mid+(upper-mid)*np.clip((t-b)/(1-b),0,1),mid));relief+=.27*noise((y+.17*z)/6,z/6,7)+.14*noise(y/3,z/4,8)
 centre=.16+.06*np.sin(y*.56+phase[ids]);g=np.exp(-((t-centre)/.19)**2);g0=np.exp(-(centre/.19)**2);g1=np.exp(-((1-centre)/.19)**2);continuous=np.maximum(0,g-g0*(1-t)-g1*t);worn=smooth(-.38,.38,noise(y/2.3,ids.astype(float)/2,61));relief+=settings['erosion_fraction']*erosion[ids]*worn*continuous*gate(ids);relief+=.045*noise(y/.85,z/.52,10)+.010*noise(y/.26,z/.24,11)
 if variant=='fractured':
  relief+=.16*angular((y+.27*z)/1.7,z/1.1,94)+.055*angular(y/.52,z/.33,95)
 rng=np.random.default_rng(q['seed']+15)
 for j in range(58):
  cy=float(rng.uniform(167,218));cz=float(rng.uniform(5,39));length=float(rng.uniform(2.3,8));slope=float(rng.uniform(-.33,.33));width=float(rng.uniform(.09,.25));depth=float(rng.uniform(.16,.48))*settings['fracture_depth_scale'];dz=z-cz;d=y-cy-slope*dz-.12*np.sin(dz*1.7+j);relief+=depth*(1-smooth(width*.12,width,abs(d)))*(1-smooth(length*.28,length*.5,abs(dz)))
 target=basis(y,z)@np.array(q['macro_coefficients'])+relief-.15;return target
 p=q['support'];low=168.1+.55*np.sin(z*.24+.8);high=p['y'][1]-.55*np.sin(z*.29);zlow=p['z'][0]+.30*np.sin(y*.19);zhigh=p['z'][1]+.40*np.sin(y*.17+.8);weight=smooth(0,p['y_fade'],y-low)*(1-smooth(-p['y_fade'],0,y-high))*smooth(0,p.get('lower_z_fade',p['z_fade']),z-zlow)*(1-smooth(-p['z_fade'],0,z-zhigh))*(1-smooth(*p['x'],x));return (target-x)*weight*q['replacement_strength']
