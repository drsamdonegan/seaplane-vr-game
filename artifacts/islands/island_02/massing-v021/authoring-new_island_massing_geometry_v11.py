"""Measured coastal erosion on the V8 inner wall; no procedural masonry courses."""
from pathlib import Path
import hashlib
import importlib.util
import numpy as np

ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('cliff_source_loader',ROOT/'scripts/game/new_island_massing_geometry_v9.py')
G=importlib.util.module_from_spec(spec);spec.loader.exec_module(G)
FIELD=None

def field(p):
    global FIELD
    if FIELD is None:
        path=ROOT/p['cliff_revision']['scan_field']
        assert hashlib.sha256(path.read_bytes()).hexdigest()==p['cliff_revision']['scan_field_sha256']
        FIELD=np.load(path)['relief_m']
        FIELD=FIELD-FIELD.mean(axis=1,keepdims=True)*p['cliff_revision']['row_mean_removal']
    return FIELD

def sample(p,u,v):
    a=field(p);x=np.clip(u,0,1)*(a.shape[1]-1);y=np.clip(v,0,1)*(a.shape[0]-1)
    ix=x.astype(int);iy=y.astype(int);fx=x-ix;fy=y-iy
    jx=np.minimum(ix+1,a.shape[1]-1);jy=np.minimum(iy+1,a.shape[0]-1)
    return (1-fx)*((1-fy)*a[iy,ix]+fy*a[jy,ix])+fx*((1-fy)*a[iy,jx]+fy*a[jy,jx])

def initialize(p):G.initialize(p);field(p)

def reshape(p,index,values):
    s=p['cliff_revision'];t=p['terrain'];g=p['geology'];v=np.array(values,dtype=float).copy()
    width=4+g['inner_rows']+4+g['outer_rows'];count=(t['steps_per_sector']+1)*width
    grid=v[:count].reshape(t['steps_per_sector']+1,width,3);inner=grid[:,4:4+g['inner_rows']]
    angles=-90+t['entrance_half_angle_deg']+(360-2*t['entrance_half_angle_deg'])*(index+np.arange(t['steps_per_sector']+1)/t['steps_per_sector'])/t['sectors']
    angle=angles[:,None];u=np.clip((angle+5)/195,0,1);z=inner[:,:,2]
    f=np.arange(1,g['inner_rows']+1)[None,:]/g['inner_rows']
    weight=(G.smooth(*s['start_fade_deg'],angle)*(1-G.smooth(*s['end_fade_deg'],angle))
            *G.smooth(2.4,5.2,z)*(1-G.smooth(.80,.96,f)))
    # Whole scan strips overlap in height with different crops/orientations.
    # The actual measured cliff supplies all recesses and ledges. A broad phase
    # drift prevents seam transitions from becoming straight horizontal bands.
    coordinate=(z-2.4)/s['scan_height_m']+s['vertical_phase_broad']*np.sin(u*12.3)+s['vertical_phase_fine']*np.sin(u*28.1+z*.06)
    index0=np.floor(coordinate/.8);q=coordinate-index0*.8
    def strip(k,height):
        along=np.where(np.mod(k,2)==0,u,1-u)
        along=along*s['horizontal_repetitions']+.37*k
        along=1-np.abs(np.mod(along,2)-1)
        along=.06+.88*along
        return sample(p,along,height)
    a=strip(index0,q);b=strip(index0-1,q+.8)
    measured=b*(1-G.smooth(0,.2,q))+a*G.smooth(0,.2,q)
    offset=np.clip(measured*s['relief_strength'],-s['maximum_recess_m'],s['maximum_projection_m'])*weight
    xy=inner[:,:,:2]-np.array([0,s['centre_y_m']]);radius=np.linalg.norm(xy,axis=2)
    inner[:,:,:2]-=xy/np.maximum(radius[:,:,None],1)*offset[:,:,None]
    return v

def sector(p,index):
    v,f,r=G.CACHE[f'SM_Island02_Sector_{index:02d}'];return reshape(p,index,v).tolist(),f,r
def floor(p):
    v,f,r=G.CACHE['SM_Island02_LagoonFloor'];return v.tolist(),f,r
def extra(p):return [(name,(G.CACHE[name][0].tolist(),G.CACHE[name][1],G.CACHE[name][2])) for name in p['extra_meshes']]
