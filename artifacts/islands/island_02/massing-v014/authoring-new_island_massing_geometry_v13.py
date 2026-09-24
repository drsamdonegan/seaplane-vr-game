"""Finite, eroded fracture seams and varied scan scale on the compact hero wall."""
from pathlib import Path
import importlib.util
import numpy as np

ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('hero_v12',ROOT/'scripts/game/new_island_massing_geometry_v12.py')
B=importlib.util.module_from_spec(spec);spec.loader.exec_module(B)
G=B.G
SCAN=B.SCAN

def initialize(p):B.initialize(p)

def reshape(p,index,values):
    t=p['terrain'];g=p['geology'];s=p['cliff_revision'];q=s['hero_profile']
    v=np.array(values,dtype=float).copy();width=4+g['inner_rows']+4+g['outer_rows']
    grid=v[:(t['steps_per_sector']+1)*width].reshape(t['steps_per_sector']+1,width,3)
    inner=grid[:,4:4+g['inner_rows']]
    angle=-90+t['entrance_half_angle_deg']+(360-2*t['entrance_half_angle_deg'])*(index+np.arange(t['steps_per_sector']+1)/t['steps_per_sector'])/t['sectors']
    angle=angle[:,None];f=np.arange(1,g['inner_rows']+1)[None,:]/g['inner_rows'];z=inner[:,:,2]
    weight=(G.smooth(*q['start_fade_deg'],angle)*(1-G.smooth(*q['end_fade_deg'],angle))
            *G.smooth(*q['foot_fade_m'],z)*(1-G.smooth(*q['crown_fade_fraction'],f)))
    if not np.any(weight):return v
    foot=grid[:,3,:2];crown=grid[:,3+g['inner_rows'],:2]
    base=foot[:,None,:]*(1-f[:,:,None])+crown[:,None,:]*f[:,:,None]
    radial=base-np.array([0,s['centre_y_m']]);radial/=np.linalg.norm(radial,axis=2)[:,:,None]
    u=np.radians(angle-q['centre_angle_deg'])*q['arc_radius_m']
    warped=u+z*q['broad_lean']+q['broad_bend_m']*np.sin(z/q['broad_bend_height_m'])
    knots=np.asarray(q['buttress_profile_m']);macro=np.interp(warped,knots[:,0],knots[:,1])
    joints=np.zeros_like(z)
    for location,width0,depth,lean,phase,low,high in q['finite_fractures']:
        # Joints terminate at unequal beds. Broken shoulders and wavering width
        # avoid the full-height straight saw cuts exposed by the V12 preview.
        bend=q['fracture_wander_m']*(np.sin(z/q['fracture_wander_height_m']+phase)+.35*np.sin(z/.93+phase))
        distance=np.abs(u-location+(z-q['fracture_pivot_z_m'])*lean+bend)
        width1=width0*(.8+.25*np.sin(z/2.1+phase))
        alive=G.smooth(low,low+2,z)*(1-G.smooth(high-2,high,z))
        joints-=depth*(1-G.smooth(0,width1,distance))*alive
    # Longer vertical crops and tighter physical width remove the stretched,
    # synchronized courses in V12. Full measured erosion supplies broken ledges.
    height=z/q['scan_height_m']+q['scan_phase_amplitude']*np.sin(u/q['scan_phase_width_m'])
    strip=np.floor(height/q['scan_overlap_interval']);vertical=height-strip*q['scan_overlap_interval']
    def measured(k,h):
        along=(u-q['scan_u_start_m'])/q['scan_width_m']+q['scan_crop_shift']*k
        along=1-np.abs(np.mod(along,2)-1)
        return SCAN.sample(p,q['scan_crop_border']+(1-2*q['scan_crop_border'])*along,h)
    blend=G.smooth(0,1-q['scan_overlap_interval'],vertical)
    erosion=(measured(strip-1,vertical+q['scan_overlap_interval'])*(1-blend)+measured(strip,vertical)*blend)*q['scan_strength']
    relief=np.clip(macro+joints+erosion,-q['maximum_recess_m'],q['maximum_projection_m'])
    replacement=base-radial*relief[:,:,None]
    inner[:,:,:2]=inner[:,:,:2]*(1-weight[:,:,None])+replacement*weight[:,:,None]
    return v

def sector(p,index):
    v,f,r=G.CACHE[f'SM_Island02_Sector_{index:02d}'];return reshape(p,index,v).tolist(),f,r

def floor(p):return B.floor(p)

def extra(p):return B.extra(p)
