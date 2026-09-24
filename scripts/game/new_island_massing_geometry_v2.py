"""Massing revision 2: rounded steep headlands and broken large cliff faces."""
from pathlib import Path
import importlib.util
import math

ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('_island02_massing_v1',ROOT/'scripts/game/new_island_massing_geometry.py')
G=importlib.util.module_from_spec(spec);spec.loader.exec_module(G)


def profile(p,theta):
    values=G.profile(p,theta)
    m=p['massing'];deg=math.degrees(theta)
    start,end=m['height_knots_deg_m'][0][0],m['height_knots_deg_m'][-1][0]
    edge=min(deg-start,end-deg)
    edge_factor=max(0.,1-edge/m['end_transition_deg'])
    side=-1 if deg<(start+end)/2 else 1
    foot=math.hypot(*values[3][:2]);outside=math.hypot(*values[-1][:2])
    for i in range(4,len(values)):
        x,y,z=values[i];radius=math.hypot(x,y)
        u=(radius-foot)/(outside-foot)
        angle=theta+side*math.radians(m['end_bulge_deg'])*edge_factor*math.sin(math.pi*u)
        # Large fractures interrupt the previous continuous ribbons. The displacement
        # is independent of the ridge height, and fades at top/foot to keep joins exact.
        if i<16:
            fraction=m['inner_bands'][i-4][1]
            cell=(theta*m['fracture_cells_per_radian']+fraction*.23)
            k=math.floor(cell);within=cell-k
            h=lambda q: (math.sin(q*127.1+31.7)*43758.5453)%1
            joint=max(0.,1-abs(within-.5)/m['fracture_joint_half_width'])
            radial=m['fracture_relief_m']*((h(k)-.5)*.6+joint*(.4+.6*h(k+41)))
            radius+=radial*math.sin(math.pi*fraction)
            z+=m['bed_break_m']*(h(k+19)-.5)*math.sin(math.pi*fraction)
        values[i]=(radius*math.cos(angle),radius*math.sin(angle),z)
    return values


def sector(p,index):
    previous=G.B.profile
    try:
        G.B.profile=profile
        return G.B.sector(p,index)
    finally:G.B.profile=previous


def floor(p):return G.floor(p)
