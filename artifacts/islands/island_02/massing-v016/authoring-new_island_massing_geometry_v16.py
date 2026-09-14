"""Steepen the arch's seaward face with unequal limestone buttresses and measured beds."""
from pathlib import Path
import importlib.util
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT=Path(__file__).resolve().parents[2]

def module(name):
    spec=importlib.util.spec_from_file_location(name,ROOT/'scripts/game'/(name+'.py'))
    value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value);return value

G=module('new_island_massing_geometry_v9')
SCAN=module('new_island_massing_geometry_v11')

def initialize(p):
    G.initialize(p);SCAN.field(p)

def sector(p,index):
    v,f,r=G.CACHE[f'SM_Island02_Sector_{index:02d}'];return v.tolist(),f,r

def floor(p):
    v,f,r=G.CACHE['SM_Island02_LagoonFloor'];return v.tolist(),f,r

def reshape(p,values,faces):
    q=p['cliff_revision']['arch_profile'];v=values.copy();x=v[:,0];y=v[:,1];z=v[:,2]
    tree=BVHTree.FromPolygons(v.tolist(),faces,all_triangles=True)
    first=np.full(len(v),np.nan)
    # Actual seaward first-hit surface, rather than the inherited loft's repeated
    # radius profile. A one-direction deformation keeps X/Z aperture dimensions.
    for i in range(len(v)):
        if z[i]<=q['foot_fade_m'][0]:continue
        hit=tree.ray_cast(Vector((float(x[i]),q['ray_start_y_m'],float(z[i]))),Vector((0,1,0)),q['ray_length_m'])[0]
        if hit is not None:first[i]=hit.y
    valid=np.isfinite(first)
    first=np.where(valid,first,y)
    angle=np.degrees(np.arctan2(x,p['cliff_revision']['centre_y_m']-y))
    envelope=(1-G.smooth(*q['seam_fade_deg'],np.abs(angle)))*G.smooth(*q['foot_fade_m'],z)
    envelope*=1-G.smooth(0,q['depth_fade_m'],np.maximum(0,y-first))
    profile=np.asarray(q['buttress_profile_m'])
    u=x+q['buttress_lean']*(z-q['lean_pivot_m'])
    macro=np.interp(u,profile[:,0],profile[:,1])
    joints=np.zeros(len(v))
    for location,width,depth,lean,low,high in q['finite_joints']:
        distance=np.abs(x-location+lean*(z-q['lean_pivot_m']))
        joints+=depth*(1-G.smooth(0,width,distance))*G.smooth(low,low+2,z)*(1-G.smooth(high-2,high,z))
    height=z/q['scan_height_m']+q['phase_amplitude']*np.sin(x/q['phase_width_m'])
    strip=np.floor(height/.8);phase=height-strip*.8
    def sample(k,h):
        along=(x-q['scan_origin_x_m'])/q['scan_width_m']+.37*k
        along=1-np.abs(np.mod(along,2)-1)
        return SCAN.sample(p,.06+.88*along,h)
    blend=G.smooth(0,.2,phase)
    erosion=(sample(strip-1,phase+.8)*(1-blend)+sample(strip,phase)*blend)*q['scan_strength']
    target=(q['front_y_m']+q['front_lean']*z+q['front_curve']*x*x-macro+joints-erosion)
    advance=np.clip(first-target,0,q['maximum_advance_m'])*envelope
    v[valid,1]-=advance[valid]
    return v

def extra(p):
    name=p['arch']['name'];v,f,r=G.CACHE[name]
    return [(name,(reshape(p,v,f).tolist(),f,r))]
