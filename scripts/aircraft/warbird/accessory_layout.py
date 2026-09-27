"""Blender-independent accessory dimensions and explicit analytic review.

This checks envelopes and pitch arithmetic before expensive native construction.
It cannot accept the actual Boolean solids, tooth contact, or final appearance.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path


def load_config():
    return json.loads(Path(__file__).with_name('accessory.json').read_text(encoding='utf-8'))


def layout(c):
    rp = c['module'] * c['input_teeth'] / 2
    ports = []
    input_phase = math.radians(c['input_phase_degrees'])
    for port in c['ports']:
        angle = math.radians(port['angle_degrees'])
        pitch_radius = c['module'] * port['teeth'] / 2
        distance = rp + pitch_radius
        # Driver tooth centre faces a follower gap along the line of centres.
        phase = (angle + math.pi + math.pi / port['teeth']
                 - (input_phase - angle) * c['input_teeth'] / port['teeth'])
        ports.append({**port, 'x': distance * math.cos(angle),
                      'y': distance * math.sin(angle), 'distance': distance,
                      'pitch_radius': pitch_radius, 'tip_radius': pitch_radius + c['module'],
                      'phase': phase})
    return ports


def audit(c):
    checks = []

    def minimum(name, value, threshold=0):
        checks.append({'name': name, 'value_m': value, 'minimum_m': threshold,
                       'pass': value > threshold})

    ports = layout(c)
    for p in ports:
        ratio = -c['input_teeth'] / p['teeth']
        checks.append({'name': p['id'] + '.ratio', 'actual': ratio,
                       'expected': p['speed_ratio'], 'pass': abs(ratio-p['speed_ratio']) < 1e-10})
        minimum(p['id']+'.gear_to_chamber', c['chamber_radius']-p['distance']-p['tip_radius'])
        minimum(p['id']+'.flange_to_cover_edge', c['housing_radius']-p['distance']-p['flange_radius'])
        minimum(p['id']+'.boss_wall', p['boss_radius']-p['bore_radius'], .004)
        minimum(p['id']+'.bolt_hole_to_outer_edge', p['flange_radius']-p['bolt_circle']-c['port_bolt_radius']*1.08, .002)
        minimum(p['id']+'.bolt_hole_to_bore', p['bolt_circle']-c['port_bolt_radius']*1.08-p['bore_radius'], .002)
        for q in ports:
            if q['id'] <= p['id']:
                continue
            d = math.hypot(p['x']-q['x'], p['y']-q['y'])
            minimum(p['id']+'/'+q['id']+'.unmeshed_gears', d-p['tip_radius']-q['tip_radius'])
            minimum(p['id']+'/'+q['id']+'.mounting_flanges', d-p['flange_radius']-q['flange_radius'])
    minimum('gears.front_axial_room', c['gear_z']-c['gear_width']/2-c['chamber_front_z'])
    minimum('gears.rear_axial_room', c['housing_split_z']-c['gear_z']-c['gear_width']/2)
    minimum('cover_bearing.containment_front', c['rear_bearing_z']-c['bearing_length']/2-c['housing_split_z'])
    minimum('cover_bearing.containment_rear', c['housing_split_z']+c['cover_gasket_thickness']+c['cover_thickness']-c['rear_bearing_z']-c['bearing_length']/2)
    minimum('cover_screw.edge_margin', c['housing_radius']-c['cover_bolt_circle']-c['cover_bolt_radius']*1.08, .002)
    minimum('cover_screw.inner_margin', c['cover_bolt_circle']-c['chamber_radius']-c['cover_bolt_radius']*1.08, .001)
    minimum('shaft.bearing_running_clearance', c['bearing_inner_radius']-c['shaft_radius'])
    minimum('gear.key_web', min(p['pitch_radius']-1.25*c['module'] for p in ports)-c['shaft_radius']-c['key_height'])
    return {'schema': 1, 'status': 'PASS' if all(x['pass'] for x in checks) else 'FAIL',
            'scope': 'Analytic envelopes, mating seat dimensions and signed gear ratios only; native mesh/visual/integration acceptance pending',
            'ports': ports, 'checks': checks, 'failures': [x for x in checks if not x['pass']],
            'known_incomplete': c['scope_limits']}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    result = audit(load_config())
    source = Path(__file__).with_name('accessory.json')
    result['config_sha256'] = hashlib.sha256(source.read_bytes()).hexdigest()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
    print(json.dumps({k:result[k] for k in ('status','scope','failures')}))
    raise SystemExit(0 if result['status']=='PASS' else 1)
