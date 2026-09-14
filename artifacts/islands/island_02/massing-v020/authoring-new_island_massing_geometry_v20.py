"""Continuously reshape the retained arch above its exact submerged mesh."""
from pathlib import Path
import importlib.util
import numpy as np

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
    q=p['cliff_revision']['arch_profile'];v=values.copy();x=values[:,0];y=values[:,1];z=values[:,2]
    angle=np.degrees(np.arctan2(x,p['cliff_revision']['centre_y_m']-y))
    side=1-G.smooth(*q['seam_fade_deg'],np.abs(angle))
    front=1-G.smooth(*q['front_depth_fade_m'],y)
    foot=G.smooth(*q['foot_fade_m'],z)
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
    advance=np.clip((z-q['foot_fade_m'][0])*q['advance_per_height']+macro-joints+erosion,0,q['maximum_advance_m'])
    v[:,1]-=advance*side*front*foot
    shoulders=np.zeros(len(v))
    for centre,width,height in q['shoulders_m']:
        shoulders+=height*np.exp(-((x-centre)/width)**2)
    v[:,2]+=shoulders*side*front*G.smooth(*q['shoulder_height_fade_m'],z)
    return v


def extra(p):
    name=p['arch']['name'];v,f,r=G.CACHE[name]
    return [(name,(reshape(p,v,f).tolist(),f,r))]
