"""Continuous limestone massing. Original shore/floor retained; geometry in local metres.

Each sector shares identical boundary profiles. Control knots describe the large ridges and
headlands; sparse ledges describe rock masses, not a repeated brick/strata surface finish.
"""
from pathlib import Path
import importlib.util
import json
import math

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('_island02_original_geometry', ROOT/'scripts/game/new_island_geometry.py')
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)
ORIGINAL_PROFILE = B.profile
BASE = json.loads((ROOT/'artifacts/islands/island_02/v001/authoring-config.json').read_text())


def knot(rows, angle):
    for (a, x), (b, y) in zip(rows, rows[1:]):
        if angle <= b:
            u = max(0, min(1, (angle-a)/(b-a)))
            # Rounded transitions between deliberate unequal geological masses.
            u = u*u*(3-2*u)
            return x*(1-u)+y*u
    return rows[-1][1]


def shoreline(theta):
    t = BASE['terrain']
    start = math.radians(-90+t['entrance_half_angle_deg'])
    step = math.radians(360-2*t['entrance_half_angle_deg'])/(t['sectors']*t['steps_per_sector'])
    at = (theta-start)/step
    lo = math.floor(at+1e-9)
    u = max(0, at-lo)
    a, b = ORIGINAL_PROFILE(BASE, start+lo*step), ORIGINAL_PROFILE(BASE, start+(lo+1)*step)
    return [tuple(x*(1-u)+y*u for x,y in zip(v,w)) for v,w in zip(a[:4],b[:4])]


def profile(p, theta):
    m = p['massing']; deg = math.degrees(theta)
    c, s = math.cos(theta), math.sin(theta)
    values = shoreline(theta)
    foot = math.hypot(*values[3][:2])
    height = knot(m['height_knots_deg_m'], deg)
    height += m['ridge_break_m']*(.65*math.sin(17*theta+.7)+.35*math.sin(31*theta+1.4))
    end = min(deg-m['height_knots_deg_m'][0][0], m['height_knots_deg_m'][-1][0]-deg)
    taper = min(1., max(0., end/m['end_transition_deg']))
    height = m['end_height_m']+(height-m['end_height_m'])*taper
    # A common offset forms buttresses; a smaller height-varying offset breaks each face.
    buttress = m['inner_buttress_m']*(.6*math.sin(13*theta+.4)+.4*math.sin(23*theta+1.8))
    for radius, fraction in m['inner_bands']:
        relief = (buttress + m['inner_secondary_m']*math.sin(19*theta+fraction*9))*fraction
        r = foot+radius+relief
        z = 2.4+(height-2.4)*fraction
        values.append((r*c,r*s,z))
    inner_top = math.hypot(*values[-1][:2])
    outer = knot(m['outer_radius_knots_deg_m'], deg)
    outer += m['outer_buttress_m']*(.6*math.sin(19*theta+1.1)+.4*math.sin(37*theta))
    outer_top = outer-m['outer_cliff_inset_m']
    if outer_top-inner_top < m['minimum_ridge_width_m']:
        raise ValueError('Ridge too thin')
    for u, factor in m['ridge_bands']:
        r = inner_top+(outer_top-inner_top)*u
        z = height*factor + m['plateau_relief_m']*math.sin(u*7+theta*8)*math.sin(math.pi*u)*taper
        values.append((r*c,r*s,z))
    outer_height = values[-1][2]
    for offset, fraction, fixed in m['outer_bands']:
        r = outer+offset
        z = fixed if fixed is not None else outer_height*fraction
        values.append((r*c,r*s,z))
    if any(math.hypot(*a[:2])>=math.hypot(*b[:2]) for a,b in zip(values,values[1:])):
        raise ValueError('Folded massing profile at '+str(deg))
    return values


def sector(p, index):
    # Reuse the tested solid topology, substituting this exact shared profile/role set.
    original = B.profile
    try:
        B.profile = profile
        return B.sector(p,index)
    finally:
        B.profile = original


def floor(p):
    return B.floor(BASE)
