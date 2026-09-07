"""Continuous metric deformation shared by Blender geometry and native foliage roots."""
import math

def smooth(t):
    t=max(0.0,min(1.0,t));return t*t*(3-2*t)

def parameters(p,angle):
    f=(angle%360)*2;i=int(f);a=f-i;rows=p['contours']
    return tuple(rows[i][k]*(1-a)+rows[(i+1)%720][k]*a for k in range(3))

def point(p,xyz):
    x,y,z=xyz;cx,cy=p['center_m'];dx=x-cx;dy=y-cy;r=math.hypot(dx,dy)
    if z<=p['fixed_height_m'] or r<1e-8:return (x,y,z)
    foot,top,edge=parameters(p,math.degrees(math.atan2(dy,dx)))
    if r<=foot:return (x,y,z)
    delta=max(0,top-foot-p['top_retreat_m'])
    radial=(r-foot)/(top-foot) if r<top else 1-smooth((r-top)/p['plateau_fade_m'])
    height=smooth((z-p['fixed_height_m'])/(p['full_height_m']-p['fixed_height_m']))
    q=(r-delta*radial*height*edge)/r
    return (cx+dx*q,cy+dy*q,z)

def points(p,xyz):
    import numpy as np
    xyz=np.asarray(xyz,dtype=np.float64);out=xyz.copy();xy=xyz[:,:2]-p['center_m'];r=np.linalg.norm(xy,axis=1)
    f=np.mod(np.degrees(np.arctan2(xy[:,1],xy[:,0])),360)*2;i=np.floor(f).astype(int);a=(f-i)[:,None]
    rows=np.asarray(p['contours']);values=rows[i]*(1-a)+rows[(i+1)%720]*a;foot,top,edge=values.T
    def ss(t):
        t=np.clip(t,0,1);return t*t*(3-2*t)
    radial=np.where(r<top,np.maximum(0,(r-foot)/(top-foot)),1-ss((r-top)/p['plateau_fade_m']))
    displacement=np.maximum(0,top-foot-p['top_retreat_m'])*radial*edge*ss((xyz[:,2]-p['fixed_height_m'])/(p['full_height_m']-p['fixed_height_m']))
    out[:,:2]=p['center_m']+xy*(1-displacement/np.maximum(r,1e-8))[:,None]
    return out
