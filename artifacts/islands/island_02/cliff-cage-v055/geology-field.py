"""Irregular merging beds and selective diagonal joints, sampled onto a PL grid."""
import numpy as np

def angular(y,z,seed):
    iy=np.floor(y); iz=np.floor(z); u=y-iy; v=z-iz
    def h(a,b): return np.mod(np.sin(a*127.1+b*311.7+seed*71.23)*43758.5453,1)*2-1
    a=h(iy,iz); b=h(iy+1,iz); c=h(iy,iz+1); d=h(iy+1,iz+1)
    return np.where(u+v<=1,a+(b-a)*u+(c-a)*v,d+(c-d)*(1-u)+(b-d)*(1-v))

def target(q,p):
    y=-p[:,1]; z=p[:,2]; a=(y-188)/30; b=(z-22)/20
    macro=np.c_[np.ones(len(y)),a,b,a*a,a*b,b*b,a*a*a,a*a*b,a*b*b,b*b*b]@q['macro_coefficients']
    rng=np.random.default_rng(q['seed']); edges=[-3.]
    while edges[-1]<22: edges.append(edges[-1]+rng.uniform(.45,1.65)*(1.6 if rng.random()<.12 else 1))
    edges=np.array(edges); s=z+.042*(y-188)+.19*np.sin(.28*y)+.1*angular(y/8,z/9,91)
    k=np.clip(np.searchsorted(edges,s)-1,0,len(edges)-2); t=np.clip((s-edges[k])/(edges[k+1]-edges[k]),0,1)
    low=rng.uniform(.08,.35,len(edges)-1)[k]; high=rng.uniform(.65,.94,len(edges)-1)[k]
    shoulder=np.minimum(np.clip(t/low,0,1),np.clip((1-t)/(1-high),0,1))
    # Long beds merge or pinch out; there is no regular rectangular block grid.
    amplitude=.12+.58*np.clip(angular(y/7.3,k*1.41,17)+.38,0,1)
    relief=-amplitude*shoulder+.32*angular((y+.18*z)/6.3,z/4.9,32)+.08*angular(y/1.2,z/.9,61)
    for cy,cz,slope,width,length,depth in [(185,6,.23,.38,3.7,.30),(192,11,-.31,.48,4.6,.25),(200,5,.17,.36,3.2,.22)]:
        distance=y-cy-slope*(z-cz); taper=np.clip(1-abs(z-cz)/length,0,1)
        relief+=depth*np.clip(1-abs(distance)/width,0,1)*taper
    return macro+relief-.1
