"""Invertible, smooth root taper; the crown and every plant pose remain fixed."""
import numpy as np
from pathlib import Path
import json
from mathutils import Vector
Q=json.loads((Path(__file__).parent/'smooth-config.json').read_text())

def deform(v,shrink,depth_local,base=Q['base_height_local_m'],cut=Q['preserve_above_local_m']):
    v=np.asarray(v,dtype=float);t=np.clip((v[:,2]-base)/(cut-base),0,1);w=1-t*t*(3-2*t);scale=1-(1-shrink)*w;out=v.copy();out[:,:2]*=scale[:,None];out[:,2]-=depth_local*w
    return out.astype(np.float32)

def signed(tree,points):
    result=[]
    for p in points:
        hit,n,_,d=tree.find_nearest(Vector(p));result.append((Vector(p)-hit).dot(n))
    return np.asarray(result)

def choose(v,samples,matrix,tree):
    M=np.asarray(matrix);local_depth_scale=float(np.linalg.norm(M[:3,2]));world=lambda p:p@M[:3,:3].T+M[:3,3]
    baseline=signed(tree,world(samples));radius=float(np.linalg.norm(world(samples)-M[:3,3],axis=1).max());choices=[]
    if baseline.max()<=Q['unchanged_exposure_tolerance_m']:return dict(shrink=1.,depth_world_m=0.,depth_local_m=0.,maximum_base_signed_m=float(baseline.max()),trials=0,original_max_signed_m=float(baseline.max()))
    for s in Q['width_factors']:
        for d in Q['depth_world_m']:choices.append((float(((1-s)*radius)**2+d*d),s,d))
    for trials,(_,s,d) in enumerate(sorted(choices),1):
        p=deform(samples,s,d/local_depth_scale);g=signed(tree,world(p))
        if g.max()<=-Q['minimum_changed_embed_m']:return dict(shrink=s,depth_world_m=d,depth_local_m=d/local_depth_scale,maximum_base_signed_m=float(g.max()),trials=trials,original_max_signed_m=float(baseline.max()))
    return dict(rejected=True,trials=len(choices),original_max_signed_m=float(baseline.max()))

def normals(v,loops,n,shrink,depth,base=Q['base_height_local_m'],cut=Q['preserve_above_local_m']):
    p=v[loops];t=np.clip((p[:,2]-base)/(cut-base),0,1);w=1-t*t*(3-2*t);dw=-6*t*(1-t)/(cut-base);s=1-(1-shrink)*w;ds=-(1-shrink)*dw
    out=np.asarray(n,dtype=float).copy();out[:,0]/=s;out[:,1]/=s;out[:,2]=(n[:,2]-ds*(p[:,0]*out[:,0]+p[:,1]*out[:,1]))/(1-depth*dw);out/=np.maximum(np.linalg.norm(out,axis=1)[:,None],1e-10)
    out[p[:,2]>=cut]=n[p[:,2]>=cut]
    return out.astype(np.float32)
