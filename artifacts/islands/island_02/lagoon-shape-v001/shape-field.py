"""Compact, connected metre-scale landform displacement; no repeated surface cells."""
import numpy as np
def smooth(a,b,x):
    t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def bump(xy,row):
    d=(xy-row['centre'])/row['radii'];return np.maximum(1-np.sum(d*d,axis=-1),0)**3
def deform(points,q):
    p=np.asarray(points,dtype=np.float64);xy=p[...,:2];z=p[...,2];r=p.copy()
    entrance=smooth(*q['entrance_y_fade_m'],xy[...,1])
    side=smooth(*q['central_x_fade_m'],abs(xy[...,0]))
    release=smooth(*q['central_protection_y_release_m'],xy[...,1])
    gate=entrance*(side+(1-side)*release);delta=np.zeros_like(xy)
    for f in q['fields']:delta+=bump(xy,f)[...,None]*f['delta']
    r[...,:2]+=gate[...,None]*delta
    fraction=np.zeros_like(z)
    for f in q['height_fields']:fraction+=bump(xy,f)*f['fraction']
    r[...,2]+=np.maximum(z-q['height_pivot_m'],0)*smooth(*q['height_fade_m'],z)*entrance*fraction
    return r
def sampled_jacobian(q):
    x,y=np.meshgrid(np.arange(-170,171,1.),np.arange(20,341,1.));p=np.stack((x.ravel(),y.ravel(),np.zeros(x.size)),1);h=.01
    dx=(deform(p+[h,0,0],q)-deform(p-[h,0,0],q))/(2*h)
    dy=(deform(p+[0,h,0],q)-deform(p-[0,h,0],q))/(2*h)
    det=dx[:,0]*dy[:,1]-dx[:,1]*dy[:,0]
    return dict(minimum=float(det.min()),maximum=float(det.max()),samples=len(det),minimum_at=p[int(det.argmin())].tolist(),scope='Finite-difference horizontal map samples at 1m spacing; not a global injectivity proof')
