"""Continuous irregular bed faces with short staggered joints and planar shoulders."""
import numpy as np
def smooth(a,b,x):
 t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def angular(y,z,seed):
 iy=np.floor(y);iz=np.floor(z);u=y-iy;v=z-iz
 def h(a,b):return np.mod(np.sin(a*127.1+b*311.7+seed*71.23)*43758.5453,1)*2-1
 a=h(iy,iz);b=h(iy+1,iz);c=h(iy,iz+1);d=h(iy+1,iz+1)
 return np.where(u+v<=1,a+(b-a)*u+(c-a)*v,d+(c-d)*(1-u)+(b-d)*(1-v))
def basis(y,z):
 a=(y-188)/30;b=(z-22)/20;return np.c_[np.ones(len(a)),a,b,a*a,a*b,b*b,a*a*a,a*a*b,a*b*b,b*b*b]
def parameters(q):
 rng=np.random.default_rng(q['seed']);edges=[-4.]
 while edges[-1]<48:edges.append(edges[-1]+rng.uniform(.65,1.75))
 rows=[]
 for k in range(len(edges)-1):
  knots=[155.+rng.uniform(-4,0)]
  while knots[-1]<225:knots.append(knots[-1]+rng.uniform(2.1,5.8))
  n=len(knots)-1;rows.append(dict(knots=np.array(knots),front=rng.uniform(-.7,.18,n),lean_y=rng.uniform(-.17,.17,n),lean_z=rng.uniform(-.23,.23,n),joint=rng.uniform(.12,.5,n+1),bevel=rng.uniform(.055,.16,n),lower=rng.uniform(.08,.24),upper=rng.uniform(.62,.87),phase=rng.uniform(0,6)))
 return np.array(edges),rows
def target(q,p):
 y=-p[:,1];z=p[:,2];edges,rows=parameters(q)
 # Shared uneven depositional warp; smooth low frequency only sets bedding dip.
 s=z+.034*(y-188)+.18*np.sin(y*.17)+.07*angular(y/8,z/9,121)
 ids=np.clip(np.searchsorted(edges,s)-1,0,len(rows)-1);t=np.clip((s-edges[ids])/(edges[ids+1]-edges[ids]),0,1);face=np.zeros(len(p));lower=np.zeros(len(p));upper=np.zeros(len(p))
 def seam(k,ys):
  # Slits fade into face planes at varying positions instead of crossing the wall.
  return .03+.20*np.clip(angular(ys/3.7+k*.63,np.full(len(ys),k*.61),51)+.15,0,.9)
 for k,row in enumerate(rows):
  ix=np.flatnonzero(ids==k)
  if not len(ix):continue
  ys=y[ix]+.10*(s[ix]-edges[k]);knots=row['knots'];j=np.clip(np.searchsorted(knots,ys)-1,0,len(knots)-2);u=np.clip((ys-knots[j])/(knots[j+1]-knots[j]),0,1);mid=row['front'][j]+row['lean_y'][j]*(u-.5)+row['lean_z'][j]*(t[ix]-.5);bevel=row['bevel'][j]
  # Each side of a block evaluates the same shared boundary depth. Runout
  # blends the shared joint toward the average of BOTH adjacent front planes;
  # blending toward each block's own plane creates a discontinuity.
  jm=np.maximum(0,j-1);jp=np.minimum(len(row['front'])-1,j+1);tt=t[ix]-.5
  leftbase=.5*(row['front'][jm]+row['lean_y'][jm]*.5+row['front'][j]-row['lean_y'][j]*.5)+.5*(row['lean_z'][jm]+row['lean_z'][j])*tt
  rightbase=.5*(row['front'][j]+row['lean_y'][j]*.5+row['front'][jp]-row['lean_y'][jp]*.5)+.5*(row['lean_z'][j]+row['lean_z'][jp])*tt
  gate=(.3+.7*np.clip(angular(ys/6,k*.83+np.zeros(len(ix)),17)+.5,0,1))*np.clip(1.6-abs(tt)*1.8,.2,1)
  left=leftbase+(row['joint'][j]-leftbase)*gate;right=rightbase+(row['joint'][j+1]-rightbase)*gate
  profile=np.where(u<bevel,left+(mid-left)*np.clip(u/bevel,0,1),np.where(u>1-bevel,mid+(right-mid)*np.clip((u-1+bevel)/bevel,0,1),mid))
  lo=seam(k,y[ix]);hi=seam(k+1,y[ix]);a=row['lower'];b=row['upper'];face[ix]=np.where(t[ix]<a,lo+(profile-lo)*np.clip(t[ix]/a,0,1),np.where(t[ix]>b,profile+(hi-profile)*np.clip((t[ix]-b)/(1-b),0,1),profile))
 # Secondary planar breaks, much smaller than the finite primary slab faces.
 face+=.17*angular((y+.12*z)/5.3,z/4.8,91)+.055*angular((y+.18*z)/.85,z/.6,94)
 return basis(y,z)@np.array(q['macro_coefficients'])+face*q['relief_scale']-.1
