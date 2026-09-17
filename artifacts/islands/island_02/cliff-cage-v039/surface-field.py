"""Deterministic layered, planar rock masses; one field for both sides of the join."""
import numpy as np
def smooth(a,b,x):
 t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def displacement(q,v):
 p=q['fractured_masses'];x=v[:,0];y=-v[:,1];z=v[:,2]
 support=smooth(p['y_support'][0],p['y_support'][0]+p['y_fade'],y)*(1-smooth(p['y_support'][1]-p['y_fade'],p['y_support'][1],y))*smooth(p['z_support'][0],p['z_support'][0]+p['z_fade'],z)*(1-smooth(p['z_support'][1]-p['z_fade'],p['z_support'][1],z))*(1-smooth(p['x_full'],p['x_end'],x))
 primary=np.zeros(len(v))
 for m in p['primary']:
  # Unequal inclined faces, clipped by diagonal corner planes: faceted shoulders,
  # rather than spherical noise or a regular stack of rectangular boxes.
  yy=(y-m['y']-m['tilt']*(z-m['z']))/(m['width']*.5);zz=(z-m['z'])/(m['height']*.5)
  edge=np.maximum.reduce([abs(yy),abs(zz),.68*abs(yy)+.61*abs(zz)])
  shoulder=np.clip((1-edge)/.35,0,1)
  face=np.clip(1+.13*yy-.17*zz,.63,1.35)
  primary=np.maximum(primary,m['depth']*shoulder*face)
 rng=np.random.default_rng(p['seed']);beds=p['beds'];relief=np.zeros(len(v))
 for i,(bottom,top) in enumerate(zip(beds,beds[1:])):
  # The same gently dipping bed boundaries traverse unequal, staggered fractures.
  warp=.20*np.sin((y-170)*.32+i*.13)+.025*(y-188)
  h=z-warp;inside=(h>=bottom)&(h<top);thick=top-bottom
  lip=np.minimum(np.clip((h-bottom)/(.20+.04*(i%3)),0,1),np.clip((top-h)/(.38+.09*(i%4)),0,1))
  start=166+rng.uniform(-2,2)
  while start<210:
   length=rng.uniform(3.1,6.9);end=start+length;mid=.5*(start+end)
   cut=y-(.06+(-1)**i*.075)*(h-bottom)
   joint=np.minimum(np.clip((cut-start)/p['joint_width_m'],0,1),np.clip((end-cut)/(.24+.10*rng.random()),0,1))
   depth=rng.uniform(*p['bed_projection_m']);slope=rng.uniform(-.13,.13)
   # Broad tilted faces and chipped ends, not narrow inset lines.
   chip=np.clip(1-np.maximum(0,abs((cut-mid)/(length*.5))-.67)*np.maximum(0,(h-bottom)/thick-.45)*1.6,.60,1)
   plate=depth*joint*lip*chip*(1+slope*(cut-mid)+.12*((h-bottom)/thick-.5))
   relief=np.maximum(relief,np.where(inside,plate,0));start=end
 return -(primary+relief)*support
