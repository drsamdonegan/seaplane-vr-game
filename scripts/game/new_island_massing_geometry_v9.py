"""Unequal limestone beds, broken ledges and vertical joints on the compact inner wall."""
from pathlib import Path
import hashlib
import bpy
import numpy as np

ROOT=Path(__file__).resolve().parents[2]
CACHE={}

def smooth(a,b,x):
    t=np.clip((x-a)/(b-a),0,1)
    return t*t*(3-2*t)

def h(a,b,seed):
    q=np.sin(a*127.1+b*311.7+seed*73.23)*43758.5453123
    return q-np.floor(q)

def initialize(p):
    s=p['cliff_revision'];source=ROOT/s['source_blend']
    assert hashlib.sha256(source.read_bytes()).hexdigest()==s['source_sha256']
    with bpy.data.libraries.load(str(source),link=False) as (available,loaded):
        loaded.objects=[n for n in available.objects if n.startswith('SM_Island02_')]
    assert len(loaded.objects)==18
    materials=set()
    for o in loaded.objects:
        assert o.type=='MESH' and all(abs(o.matrix_world[i][j]-(1 if i==j else 0))<1e-7 for i in range(4) for j in range(4))
        m=o.data;materials.update(m.materials)
        CACHE[o.name]=(np.array([(v.co.x,-v.co.y,v.co.z) for v in m.vertices]),
                       [tuple(reversed(f.vertices[:])) for f in m.polygons],
                       [m.materials[f.material_index].name.removeprefix('Island02_') for f in m.polygons])
        bpy.data.objects.remove(o,do_unlink=True)
        if m.users==0:bpy.data.meshes.remove(m)
    for m in materials:
        if m.users==0:bpy.data.materials.remove(m)

def reshape(p,index,values):
    s=p['cliff_revision'];t=p['terrain'];g=p['geology'];v=np.array(values,dtype=float).copy()
    width=4+g['inner_rows']+4+g['outer_rows'];count=(t['steps_per_sector']+1)*width
    grid=v[:count].reshape(t['steps_per_sector']+1,width,3)
    inner=grid[:,4:4+g['inner_rows']]
    angles=-90+t['entrance_half_angle_deg']+(360-2*t['entrance_half_angle_deg'])*(index+np.arange(t['steps_per_sector']+1)/t['steps_per_sector'])/t['sectors']
    angle=angles[:,None];u=np.radians(angle)*s['arc_radius_m'];z=inner[:,:,2]
    f=np.arange(1,g['inner_rows']+1)[None,:]/g['inner_rows']
    weight=(smooth(*s['start_fade_deg'],angle)*(1-smooth(*s['end_fade_deg'],angle))
            *smooth(2.4,5.2,z)*(1-smooth(.80,.96,f)))
    # Gently dipping beds have unequal thickness. Their elevations are continuous
    # across sectors; joints and tilted faces break their lateral continuity.
    height=z+.38*np.sin(u*.11)+.17*np.sin(u*.37+z*.04)
    levels=np.array(s['bed_heights_m']);band=np.clip(np.searchsorted(levels,height,side='right')-1,0,len(levels)-2)
    q=np.clip((height-levels[band])/(levels[band+1]-levels[band]),0,1)
    cell_width=4+7*h(band,0,19);cell_pos=(u+13*h(band,0,23))/cell_width
    cell=np.floor(cell_pos);across=cell_pos-cell
    profile=np.interp(q,[0,.10,.25,.75,.91,1],[-.55,-.75,1,.64,-.12,-.55])
    ledge=profile*s['bed_relief_m']*(.75+.55*h(cell,band,31))
    joint=(1-smooth(0,.085,np.minimum(across,1-across)))*s['joint_depth_m']*(.75+.5*h(cell,band,47))
    tilt=(across-.5)*(.4+.45*h(cell,band,61))+(q-.5)*(.35*h(cell,band,71)-.15)
    # Larger, interrupted resistant banks sit above the eroded lower beds.
    banks=np.zeros_like(z)
    for height0,amount in s['resistant_banks_m']:
        distance=np.abs(height-(height0+.45*np.sin(u*.09)))
        banks+=amount*np.clip(1-distance/2.2,0,1)*(.6+.4*h(np.floor(u/15),height0,83))
    offset=np.clip(ledge-joint+tilt+banks,-s['maximum_recess_m'],s['maximum_projection_m'])*weight
    xy=inner[:,:,:2]-np.array([0,s['centre_y_m']]);radius=np.linalg.norm(xy,axis=2)
    inner[:,:,:2]-=xy/np.maximum(radius[:,:,None],1)*offset[:,:,None]
    return v

def sector(p,index):
    v,f,r=CACHE[f'SM_Island02_Sector_{index:02d}']
    return reshape(p,index,v).tolist(),f,r

def floor(p):
    v,f,r=CACHE['SM_Island02_LagoonFloor'];return v.tolist(),f,r

def extra(p):return [(name,(CACHE[name][0].tolist(),CACHE[name][1],CACHE[name][2])) for name in p['extra_meshes']]
