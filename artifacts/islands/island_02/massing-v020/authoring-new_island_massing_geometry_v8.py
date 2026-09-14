"""Reshape the compact lagoon bed and beach while retaining the V7 dry cliffs/arch."""
from pathlib import Path
import hashlib
import bpy
import numpy as np

ROOT=Path(__file__).resolve().parents[2]
CACHE={}

def smooth(a,b,x):
    t=np.clip((x-a)/(b-a),0,1)
    return t*t*(3-2*t)

def initialize(p):
    source=ROOT/p['shore_revision']['source_blend']
    assert hashlib.sha256(source.read_bytes()).hexdigest()==p['shore_revision']['source_sha256']
    with bpy.data.libraries.load(str(source),link=False) as (available,loaded):
        loaded.objects=[n for n in available.objects if n.startswith('SM_Island02_')]
    assert len(loaded.objects)==18
    mats=set()
    for o in loaded.objects:
        assert o.type=='MESH' and all(abs(o.matrix_world[i][j]-(1 if i==j else 0))<1e-7 for i in range(4) for j in range(4))
        m=o.data;mats.update(m.materials)
        CACHE[o.name]=(np.array([(v.co.x,-v.co.y,v.co.z) for v in m.vertices]),
                       [tuple(reversed(f.vertices[:])) for f in m.polygons],
                       [m.materials[f.material_index].name.removeprefix('Island02_') for f in m.polygons])
        bpy.data.objects.remove(o,do_unlink=True)
        if m.users==0:bpy.data.meshes.remove(m)
    for m in mats:
        if m.users==0:bpy.data.materials.remove(m)

def reshape(p,values):
    s=p['shore_revision'];a=np.array(values,dtype=float).copy()
    x=a[:,0].copy();y=a[:,1]-s['centre_y_m'];z=a[:,2].copy()
    radius=np.hypot(x,y);angle=np.arctan2(y,x)
    delta=np.arctan2(np.sin(angle-np.pi/2),np.cos(angle-np.pi/2))
    north=np.exp(-(delta/np.radians(s['beach_half_width_deg']))**4)
    # The upper cliff foot, outer coast and jetty hinge corridor remain exact.
    inward=(s['beach_advance_m']*north*(.82+.18*np.sin(angle*3+.8))
            *smooth(-14,-6.8,z)*(1-smooth(.35,2.4,z))
            *(1-smooth(88,106,radius))*smooth(6,13,np.abs(x)))
    scale=1-inward/np.maximum(radius,1)
    a[:,0]=x*scale;a[:,1]=s['centre_y_m']+y*scale
    d=s['retained_depth_m']
    a[:,2]=np.where(z < -d,-d+(z+d)*s['deep_compression'],z)
    # Avoid roundoff at untouched coordinates; this also makes canopy support proof exact.
    a[inward==0,:2]=np.array(values)[inward==0,:2]
    return a

def definition(p,name):
    v,f,r=CACHE[name]
    return reshape(p,v).tolist(),f,r

def sector(p,index):return definition(p,f'SM_Island02_Sector_{index:02d}')
def floor(p):return definition(p,'SM_Island02_LagoonFloor')
def extra(p):return [(name,definition(p,name)) for name in p['extra_meshes']]
