"""Piecewise affine interpolation of shared final-space cage control vertices."""
from pathlib import Path
import numpy as np,math
H=Path(__file__).parent

def smooth(a,b,x):
    t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)

def diagnostic(q,current,top,chart=None):
    assert chart is not None
    d=np.load(H/'face-cage.npz');v=d['control_vertices_m'];f=d['control_triangles'];coords=d['control_coordinates']
    xy=chart[:,:2]*[1,-1]-q['centre_xy_m'];u=(np.arctan2(xy[:,1],xy[:,0])-math.radians(q['chart_angle_deg']))*q['chart_radius_m'];points=np.c_[u,current[:,2]]
    owner=np.full(len(points),-1,np.int32);out=np.zeros_like(current,dtype=float)
    for i,tri in enumerate(f):
        a,b,c=coords[tri];m=np.c_[b-a,c-a];assert np.linalg.det(m)>0
        inside=(owner<0)&np.all(points>=np.minimum.reduce([a,b,c])-1e-9,axis=1)&np.all(points<=np.maximum.reduce([a,b,c])+1e-9,axis=1)
        ids=np.flatnonzero(inside)
        if not len(ids):continue
        uv=(points[ids]-a)@np.linalg.inv(m).T;ok=(uv[:,0]>=-1e-9)&(uv[:,1]>=-1e-9)&(uv.sum(1)<=1+1e-9);ids=ids[ok];uv=uv[ok]
        out[ids]=(1-uv.sum(1))[:,None]*v[tri[0]]+uv[:,0,None]*v[tri[1]]+uv[:,1,None]*v[tri[2]];owner[ids]=i
    z=current[:,2];weight=smooth(*q['lower_fade_m'],z)*(1-smooth(top-q['top_fade_below_m'][0],top-q['top_fade_below_m'][1],z))
    # Stable original chart is used only to protect the two external section ends.
    if chart is not None:
        xy=chart[:,:2]*[1,-1]-q['centre_xy_m'];u=(np.arctan2(xy[:,1],xy[:,0])-math.radians(q['chart_angle_deg']))*q['chart_radius_m']
        distance=np.min([abs(u-np.interp(z,d['z_m'],b)) for b in d['boundaries_u_m']],axis=0);weight*=smooth(0,q['boundary_fade_m'],distance)
    else:
        # Conservative review-only exclusion of the external blend zones in final space.
        weight*=smooth(0,4,-current[:,1]-169)*smooth(0,4,216+current[:,1])
    weight[owner<0]=0
    return dict(owner=owner,weight=weight,target=out)

def make(q):
    def evaluate(chart,current,top,return_chart=False):
        if return_chart:return chart.copy()
        d=diagnostic(q,current,top,chart);out=current.copy();out[:,:2]+=(d['target'][:,:2]-current[:,:2])*d['weight'][:,None]
        return out
    return evaluate
