"""Extend V14's measured thin bedding into the adjoining lagoon walls."""
from pathlib import Path
import copy
import importlib.util
import numpy as np
ROOT=Path(__file__).resolve().parents[2]

def module(name,alias):
    spec=importlib.util.spec_from_file_location(alias,ROOT/'scripts/game'/(name+'.py'))
    value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value);return value

B=module('new_island_massing_geometry_v13','adjoining_wall_profile')
ORIGINAL=module('new_island_massing_geometry_v9','original_profile_loader')

def initialize(p):
    B.initialize(p)
    old=copy.deepcopy(p);old['cliff_revision'].update(p['cliff_revision']['profile_base'])
    ORIGINAL.initialize(old)

def sector(p,index):
    name=f'SM_Island02_Sector_{index:02d}'
    current,faces,roles=B.G.CACHE[name]
    source=ORIGINAL.CACHE[name][0]
    # Reconstruct from the original backing rather than applying displacement a
    # second time to V14. Retain the accepted central wall's coordinates exactly.
    desired=B.reshape(p,index,source)
    t=p['terrain'];g=p['geology'];width=4+g['inner_rows']+4+g['outer_rows']
    angle=-90+t['entrance_half_angle_deg']+(360-2*t['entrance_half_angle_deg'])*(index+np.arange(t['steps_per_sector']+1)/t['steps_per_sector'])/t['sectors']
    lo,hi=p['cliff_revision']['retained_central_degrees']
    rows=np.flatnonzero((angle>=lo)&(angle<=hi))
    for row in rows:desired[row*width:(row+1)*width]=current[row*width:(row+1)*width]
    return desired.tolist(),faces,roles

def floor(p):return B.floor(p)
def extra(p):return B.extra(p)
