"""Dimensional checks for the original oil-pump construction candidate."""
import json
import math
from pathlib import Path


def load_config():
    return json.loads(Path(__file__).with_name('oil_pump.json').read_text(encoding='utf-8'))


def audit(path=None):
    c=load_config();a=json.loads(Path(__file__).with_name('accessory.json').read_text(encoding='utf-8'))
    port=next(p for p in a['ports'] if p['id']=='oil_pump')
    rows=[]
    def positive(name,value,minimum=0):rows.append({'name':name,'value':value,'minimum':minimum,'pass':value>minimum})
    def equal(name,value,expected):rows.append({'name':name,'value':value,'expected':expected,'pass':abs(value-expected)<1e-9})
    equal('gear_pitch_centres',math.dist(*c['gear_centres']),c['teeth']*c['module'])
    positive('gear_tip_to_cavity',c['cavity_radius']-c['module']*(c['teeth']/2+1))
    positive('drive_gear_root_web',c['module']*(c['teeth']/2-1.25)-c['drive_radius']-.001)
    equal('mount_flange',c['flange_radius'],port['flange_radius'])
    equal('mount_bolt_circle',c['mount_bolt_circle'],port['bolt_circle'])
    equal('mount_bolt_radius',c['mount_bolt_radius'],a['port_bolt_radius'])
    positive('mount_bolt_head_inner_seat_margin',c['mount_bolt_circle']-c['mount_bolt_radius']*1.65-c['flange_flat_inner_radius'])
    positive('mount_bolt_head_outer_seat_margin',c['flange_radius']-c['mount_bolt_circle']-c['mount_bolt_radius']*1.65)
    positive('coupling_shoulder_gap',c['drive_front_z']+c['tang_length']-c['coupling_rear_z'],.0001)
    mount_z=a['mount_face_z']+a['port_gasket_thickness']
    positive('drive_to_accessory_shaft_gap',mount_z+c['drive_front_z']-a['shaft_rear_z'])
    # accessory.py mills the output tang from shaft_rear_z - .014 onward.
    positive('coupling_accessory_round_shoulder_gap',mount_z+c['coupling_front_z']-(a['shaft_rear_z']-.014),.0001)
    positive('coupling_pad_radial_room',port['bore_radius']-c['coupling_radius'])
    positive('housing_gear_side_wall',c['body_depth']/2-c['cavity_radius'])
    positive('relief_radial_seat_clearance',c['relief_bore_radius']-.0061)
    positive('relief_spring_bore_clearance',c['relief_bore_radius']-(.0043+.00045))
    widths=[]
    plates=[(c['front_z'][1],c['separator_z'][0]),(c['separator_z'][1],c['rear_z'][0])]
    for s,(front,rear) in zip(c['stages'],plates):
        positive(s['id']+'.front_face_gap',s['gear_z'][0]-front)
        positive(s['id']+'.rear_face_gap',rear-s['gear_z'][1])
        positive(s['id']+'.passage_cast_wall',(s['body_z'][1]-s['body_z'][0])/2-s['passage_radius'])
        widths.append(s['gear_z'][1]-s['gear_z'][0])
    positive('scavenge_width_exceeds_pressure',widths[1]-widths[0])
    result={'status':'PASS' if all(r['pass'] for r in rows) else 'FAIL','checks':rows,
            'failures':[r for r in rows if not r['pass']],
            'nominal_stage_width_ratio':widths[1]/widths[0],
            'scope':'Original dimensions and nominal assembled fits only; no native mesh, flow or pressure acceptance.'}
    if path:Path(path).write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    return result


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser();parser.add_argument('--output');args=parser.parse_args()
    result=audit(args.output);print(json.dumps({k:v for k,v in result.items() if k!='checks'}))
    raise SystemExit(0 if result['status']=='PASS' else 1)
