"""Bounded vertical field in island-local Unreal metres, shared by every mesh."""
import numpy as np

def smooth(a,b,x):
    t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)

def guides(vertices,q):
    g=np.concatenate([vertices[n][:33640].reshape(145,232,3)[:,3] for n in sorted(vertices) if '_Sector_' in n])
    xy=g[:,:2]-q['centre_xy_m'];a=np.arctan2(xy[:,1],xy[:,0]);r=np.linalg.norm(xy,axis=1)
    order=np.argsort(a);a=a[order];r=r[order];z=g[order,2]
    unique=np.r_[True,np.diff(a)>1e-8];a=a[unique];r=r[unique];z=z[unique]
    gaps=np.diff(a)
    # The inspected 44-degree entrance intentionally has no sector guides.
    assert np.all(gaps>0) and np.count_nonzero(gaps>np.radians(1))==1
    assert abs(np.max(gaps)-np.radians(44))<1e-5
    return a,r,z

def deform(v,q,guide):
    a,r,z=guide;xy=v[:,:2]-q['centre_xy_m'];theta=np.arctan2(xy[:,1],xy[:,0]);radius=np.linalg.norm(xy,axis=1)
    foot=np.interp(theta,a,r,period=2*np.pi);toe=np.interp(theta,a,z,period=2*np.pi)
    target=q['target_toe_mean_z_m']+.22*np.sin(9*theta+.8)+.13*np.sin(17*theta-.3)
    drop=np.maximum(0,toe-target)
    weight=smooth(*q['radial_inner_fade_m'],radius-foot)*(1-smooth(*q['radial_outer_fade_m'],radius-foot))
    weight*=smooth(*q['entrance_fade_y_m'],v[:,1])
    beach=np.linalg.norm((v[:,:2]-q['beach_centre_xy_m'])/q['beach_radii_xy_m'],axis=1)
    weight*=smooth(*q['beach_fade_radius'],beach)
    # Piecewise linear height ramp is monotone after displacement: the minimum
    # vertical derivative is 1-max(drop)/(bank-low), which remains positive.
    h=np.clip((v[:,2]-q['low_unchanged_z_m'])/(q['bank_z_m']-q['low_unchanged_z_m']),0,1)
    h*=np.clip((q['upper_unchanged_z_m']-v[:,2])/(q['upper_unchanged_z_m']-q['bank_z_m']),0,1)
    out=v.copy();out[:,2]-=drop*weight*h
    return out
