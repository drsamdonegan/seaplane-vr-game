"""Joined lagoon bathymetry and a broader beach shelf; V4 cliffs and dry shore retained."""
from pathlib import Path
import importlib.util
import math

ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('_island02_geology4',ROOT/'scripts/game/new_island_massing_geometry_v4.py')
G=importlib.util.module_from_spec(spec);spec.loader.exec_module(G)
ORIGINAL_PROFILE=G.B.profile


def initialize(p):G.initialize(p)


def shelf_z(p,theta):
    s=p['lagoon'];delta=math.atan2(math.sin(theta-math.pi/2),math.cos(theta-math.pi/2))
    weight=math.exp(-(delta/math.radians(s['shelf_half_width_deg']))**4)
    return -14+(14-s['beach_shelf_depth_m'])*weight


def profile(p,theta):
    v=ORIGINAL_PROFILE(p,theta);x,y,_=v[0]
    v[0]=(x,y,shelf_z(p,theta))
    return v


def sector(p,index):
    original=G.B.profile
    try:
        G.B.profile=profile
        return G.sector(p,index)
    finally:G.B.profile=original


def floor(p):
    t=p['terrain'];s=p['lagoon'];n=t['sectors']*t['steps_per_sector']
    start=math.radians(-90+t['entrance_half_angle_deg']);span=math.radians(360-2*t['entrance_half_angle_deg'])
    angles=[start+span*i/n for i in range(n+1)]
    gap=2*math.pi-span
    angles.extend(start+span+gap*i/s['entrance_floor_steps'] for i in range(1,s['entrance_floor_steps']))
    outline=[]
    for theta in angles:
        x,y,_=G.B.shoreline(theta)[0];r=math.hypot(x,y);z=shelf_z(p,theta)
        if theta>start+span:
            blend=math.sin(math.pi*(theta-start-span)/gap)**2
            r+=s['entrance_extension_m']*blend
            z=z*(1-blend)+s['outer_floor_z_m']*blend
        # Covered-angle boundary XY uses the exact interpolated shore coordinate,
        # not a re-projected ellipse. Native vertex matching verifies this seam.
        scale=r/math.hypot(x,y);outline.append((x*scale,y*scale,z))
    count=len(outline);vertices=[(0,0,t['floor_centre_z_m'])];faces=[]
    rings=[]
    for f in s['floor_rings']:
        ring=[]
        for x,y,z in outline:
            ring.append(len(vertices));vertices.append((x*f,y*f,t['floor_centre_z_m']*(1-f**s['floor_curve'])+z*f**s['floor_curve']))
        rings.append(ring)
    for i in range(count):faces.append((0,rings[0][i],rings[0][(i+1)%count]))
    for inside,outside in zip(rings,rings[1:]):
        for i in range(count):
            j=(i+1)%count;a,b,c,d=inside[i],outside[i],inside[j],outside[j]
            faces.extend([(a,b,d),(a,d,c)])
    lower=[]
    for x,y,_ in outline:lower.append(len(vertices));vertices.append((x,y,t['bottom_z_m']))
    bottom=len(vertices);vertices.append((0,0,t['bottom_z_m']))
    for i in range(count):
        j=(i+1)%count;a,b,c,d=rings[-1][i],rings[-1][j],lower[i],lower[j]
        faces.extend([(a,c,d),(a,d,b),(bottom,d,c)])
    return vertices,faces,['seabed']*len(faces)
