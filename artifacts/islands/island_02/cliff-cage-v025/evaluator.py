"""Spatially indexed exact affine interpolation of the geological control surface."""
from pathlib import Path
import numpy as np,math
H=Path(__file__).parent;CACHE={}
def smooth(a,b,x):
    t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def compiled(q):
    path=H/'face-cage.npz';key=(path.stat().st_mtime_ns,path.stat().st_size,q.get('cage_spatial_bin_m',1.))
    if CACHE.get('key')==key:return CACHE['data']
    d=np.load(path);v=d['control_vertices_m'];f=d['control_triangles'];c=d['control_coordinates'][f];matrix=np.stack([c[:,1]-c[:,0],c[:,2]-c[:,0]],axis=2);assert np.all(np.linalg.det(matrix)>0)
    inv=np.linalg.inv(matrix);low=c.min(1);high=c.max(1);step=key[-1];bins={}
    for i,(a,b) in enumerate(zip(np.floor((low-1e-9)/step).astype(int),np.floor((high+1e-9)/step).astype(int))):
        for x in range(a[0],b[0]+1):
            for y in range(a[1],b[1]+1):bins.setdefault((x,y),[]).append(i)
    result=dict(vertices=v,faces=f,coords=c,inverse=inv,low=low,high=high,bins=bins,step=step,z_m=d['z_m'],boundaries=d['boundaries_u_m']);CACHE.update(key=key,data=result);return result
def diagnostic(q,current,top,chart=None):
    assert chart is not None;d=compiled(q);xy=chart[:,:2]*[1,-1]-q['centre_xy_m'];u=(np.arctan2(xy[:,1],xy[:,0])-math.radians(q['chart_angle_deg']))*q['chart_radius_m'];points=np.c_[u,current[:,2]]
    owner=np.full(len(points),-1,np.int32);out=np.zeros_like(current,dtype=float);cells=np.floor(points/d['step']).astype(np.int32);order=np.lexsort((cells[:,1],cells[:,0]));ordered=cells[order];starts=np.r_[0,np.flatnonzero(np.any(np.diff(ordered,axis=0),axis=1))+1,len(order)]
    for start,end in zip(starts[:-1],starts[1:]):
        ids=order[start:end];key=tuple(ordered[start]);candidates=d['bins'].get(key,[])
        for i in candidates:
            selected=ids[(owner[ids]<0)&np.all(points[ids]>=d['low'][i]-1e-9,axis=1)&np.all(points[ids]<=d['high'][i]+1e-9,axis=1)]
            if not len(selected):continue
            bary=(points[selected]-d['coords'][i,0])@d['inverse'][i].T;ok=(bary[:,0]>=-1e-8)&(bary[:,1]>=-1e-8)&(bary.sum(1)<=1+1e-8);selected=selected[ok];bary=bary[ok];tri=d['faces'][i]
            out[selected]=(1-bary.sum(1))[:,None]*d['vertices'][tri[0]]+bary[:,0,None]*d['vertices'][tri[1]]+bary[:,1,None]*d['vertices'][tri[2]];owner[selected]=i
    z=current[:,2];weight=smooth(*q['lower_fade_m'],z)*(1-smooth(top-q['top_fade_below_m'][0],top-q['top_fade_below_m'][1],z));distance=np.min([abs(u-np.interp(z,d['z_m'],b)) for b in d['boundaries']],axis=0);weight*=smooth(0,q['boundary_fade_m'],distance);weight[owner<0]=0
    return dict(owner=owner,weight=weight,target=out)
def make(q):
    def evaluate(chart,current,top,return_chart=False):
        if return_chart:return chart.copy()
        d=diagnostic(q,current,top,chart);out=current.copy();out[:,:2]+=(d['target'][:,:2]-current[:,:2])*(d['weight'][:,None]**np.asarray(q.get('axis_fade_powers',[1,1])));return out
    return evaluate
