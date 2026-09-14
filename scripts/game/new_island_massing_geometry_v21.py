"""Smooth, broad arch buttresses without stretching narrow joints across the crown."""
from pathlib import Path
import importlib.util
import numpy as np

ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('arch_retained_source',ROOT/'scripts/game/new_island_massing_geometry_v9.py')
G=importlib.util.module_from_spec(spec);spec.loader.exec_module(G)

def initialize(p):G.initialize(p)
def sector(p,index):
    v,f,r=G.CACHE[f'SM_Island02_Sector_{index:02d}'];return v.tolist(),f,r
def floor(p):
    v,f,r=G.CACHE['SM_Island02_LagoonFloor'];return v.tolist(),f,r

def reshape(p,values):
    q=p['cliff_revision']['arch_profile'];v=values.copy();x,y,z=values.T
    angle=np.degrees(np.arctan2(x,p['cliff_revision']['centre_y_m']-y))
    side=1-G.smooth(*q['seam_fade_deg'],np.abs(angle))
    # The loft's real end profile bends across its width. A polar-angle mask alone
    # does not pin every shared vertex. Anchor the actual two neighbouring seams.
    neighbours=np.concatenate([G.CACHE[f'SM_Island02_Sector_{i:02d}'][0] for i in (0,15)])
    keys={tuple(v) for v in np.round(neighbours,5)}
    seam=values[np.array([tuple(v) in keys for v in np.round(values,5)])]
    assert len(seam)>100,'Actual shared arch endpoints were not found'
    distances=np.empty(len(values))
    for start in range(0,len(values),512):
        distances[start:start+512]=np.sqrt(((values[start:start+512,None,:]-seam[None,:,:])**2).sum(2)).min(1)
    side*=G.smooth(0,q['joined_profile_fade_m'],distances)
    front=1-G.smooth(*q['front_depth_fade_m'],y)
    foot=G.smooth(*q['foot_fade_m'],z)
    macro=np.zeros(len(v))
    for centre,width,depth in q['broad_buttresses_m']:
        macro+=depth*np.exp(-((x-centre)/width)**2)
    advance=np.minimum(q['maximum_advance_m'],np.maximum(0,z-q['foot_fade_m'][0])*q['advance_per_height']+macro)
    v[:,1]-=advance*side*front*foot
    return v

def extra(p):
    name=p['arch']['name'];v,f,r=G.CACHE[name]
    return [(name,(reshape(p,v).tolist(),f,r))]
