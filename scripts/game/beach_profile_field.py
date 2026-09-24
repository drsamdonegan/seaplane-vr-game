"""Smooth vertical beach adjustment in current Unreal world centimetres."""
import numpy as np

def smooth(a,b,x):
    t=np.clip((x-a)/(b-a),0,1)
    return t*t*(3-2*t)

def world_points(p,points):
    q=np.asarray(points,dtype=np.float64).copy();x,y,z=q.T;c=p['field']
    weight=smooth(c['x_min'],c['x_min']+c['edge_fade'],x)*(1-smooth(c['x_max']-c['edge_fade'],c['x_max'],x))
    weight*=smooth(c['y_min'],c['y_min']+c['edge_fade'],y)*(1-smooth(c['y_max']-c['edge_fade'],c['y_max'],y))
    a=np.abs(z);inner=c['inner_height'];outer=c['fixed_height'];s=c['inner_slope_ratio']
    t=np.clip((a-inner)/(outer-inner),0,1);d=outer-inner
    curved=(2*t**3-3*t**2+1)*(inner*s)+(t**3-2*t**2+t)*d*s+(-2*t**3+3*t**2)*outer+(t**3-t**2)*d
    changed=np.where(a<=inner,a*s,np.where(a<outer,curved,a))*np.sign(z)
    q[:,2]=z+(changed-z)*weight
    return q

def source_points(p,points):
    q=np.asarray(points,dtype=np.float64).copy();scale=np.asarray(p['source_to_world_scale']);offset=np.asarray(p['source_to_world_offset'])
    world=q*scale+offset;world=world_points(p,world)
    return (world-offset)/scale
