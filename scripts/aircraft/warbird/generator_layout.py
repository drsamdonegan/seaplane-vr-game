"""Analytic generator/gearbox installation checks; no native acceptance claim."""
import argparse
import hashlib
import json
import math
from pathlib import Path


def coil_paths(c):
    """Continuous lap coils, including the return between each pair of turns."""
    def p(a,r,z):return (r*math.cos(a),r*math.sin(a),z)
    def winding(a,r,z,offset):return (r*math.cos(a)-offset*math.sin(a),r*math.sin(a)+offset*math.cos(a),z)
    n=c['armature_slot_count'];pitch=math.tau/n
    paths=[]
    for i in range(n):
        a=i*pitch;b=a+c['coil_pitch_slots']*pitch
        points=[p(a+pitch/2,.0313,.208)]
        turns=c.get('coil_turns',1)
        for turn in range(turns):
            offset=(turn-(turns-1)/2)*c.get('coil_turn_pitch',.0013)
            front_z=c['armature_front_z']-.006-turn*.0015
            upper_r=.0407+turn*c.get('coil_turn_radial_pitch',.0006)
            lower_r=.0357-turn*c.get('coil_turn_radial_pitch',.0006)
            if not turn:points.append(winding(a,upper_r,c['armature_rear_z']+.003,offset))
            points.append(winding(a,upper_r,front_z,offset))
            for j in range(1,25):
                t=j/24;points.append(winding(a+(b-a)*t,upper_r+(lower_r-upper_r)*t,front_z-.024*t,offset))
            back_z=c['armature_rear_z']+.009
            points.append(winding(b,lower_r,back_z,offset))
            if turn+1<turns:
                next_offset=offset+c.get('coil_turn_pitch',.0013)
                for j in range(1,25):
                    t=j/24
                    points.append(winding(b+(a-b)*t,lower_r+(upper_r+c.get('coil_turn_radial_pitch',.0006)-lower_r)*t,
                                          back_z+.009*t,offset+(next_offset-offset)*t))
        # Adjacent coils terminate on the same bar at distinct solder positions.
        points.append(p((i+1.5)*pitch,.0313,.210))
        paths.append(points)
    return paths


def segment_distance(a,b,c,d):
    """Closest distance between finite line segments, including parallel segments."""
    def sub(x,y):return tuple(i-j for i,j in zip(x,y))
    def dot(x,y):return sum(i*j for i,j in zip(x,y))
    u,v,w=sub(b,a),sub(d,c),sub(a,c)
    aa,bb,cc,dd,ee=dot(u,u),dot(u,v),dot(v,v),dot(u,w),dot(v,w)
    if aa<1e-24 or cc<1e-24:raise ValueError('Zero-length winding segment')
    denominator=aa*cc-bb*bb
    s=max(0,min(1,(bb*ee-cc*dd)/denominator)) if denominator>1e-20 else 0
    t=(bb*s+ee)/cc
    if t<0:t=0;s=max(0,min(1,-dd/aa))
    elif t>1:t=1;s=max(0,min(1,(bb-dd)/aa))
    return math.sqrt(sum((w[i]+s*u[i]-t*v[i])**2 for i in range(3)))


def winding_route_review(c):
    paths=coil_paths(c);rows=[]
    # Rotational repetition permits checking every pair against coil01. This
    # covers all relative slot offsets while preserving the exact native routes.
    for j in range(1,len(paths)):
        minimum=min(segment_distance(a,b,x,y) for a,b in zip(paths[0],paths[0][1:])
                    for x,y in zip(paths[j],paths[j][1:]))
        gap=minimum-2*c['coil_route_radius']
        rows.append({'coil_a':1,'coil_b':j+1,'centreline_distance_m':minimum,
                     'conservative_surface_gap_m':gap,'pass':gap>0})
    wire=paths[0];own=[]
    for i in range(len(wire)-1):
        for j in range(i+2,len(wire)-1):
            gap=segment_distance(wire[i],wire[i+1],wire[j],wire[j+1])-2*c['coil_route_radius']
            own.append({'segment_a':i,'segment_b':j,'surface_gap_m':gap})
    nearest=min(own,key=lambda r:r['surface_gap_m'])
    self_review={'status':'PASS' if nearest['surface_gap_m']>0 else 'FAIL',
                 'minimum':nearest,'pairs':len(own)}
    return {'status':'PASS' if all(x['pass'] for x in rows) and self_review['status']=='PASS' else 'FAIL',
            'pairs':rows,'self_review':self_review,'turns_per_coil':c['coil_turns'],
            'scope':'Swept centreline-envelope separation for all repeated coil offsets and nonadjacent segments within a coil. Does not prove slot fit, native surfaces, appearance or electrical correctness.'}


def audit():
    directory=Path(__file__).parent
    c=json.loads((directory/'generator.json').read_text(encoding='utf-8'))
    a=json.loads((directory/'accessory.json').read_text(encoding='utf-8'))
    port=next(p for p in a['ports'] if p['id']=='generator')
    checks=[]
    def check(name,value,minimum=0):
        checks.append({'name':name,'value_m':value,'minimum_m':minimum,'pass':value>minimum})
    def equal(name,actual,expected):
        checks.append({'name':name,'actual':actual,'expected':expected,'pass':abs(actual-expected)<1e-9})
    equal('mount.flange_radius',c['flange_radius'],port['flange_radius'])
    equal('mount.bolt_circle',c['mount_bolt_circle'],port['bolt_circle'])
    equal('mount.bolt_count',c['mount_bolt_count'],port['bolt_count'])
    equal('mount.bolt_radius',c['mount_bolt_radius'],a['port_bolt_radius'])
    check('mount.washer_outer_seat_margin',c['flange_radius']-c['mount_bolt_circle']-c['mount_bolt_radius']*2)
    check('mount.socket_to_casing_radial_gap',c['mount_bolt_circle']-c['mount_socket_radius']-c['body_radius'])
    check('rotor.pole_air_gap',c['pole_inner_radius']-c['armature_radius'])
    check('armature.shaft_web',c['armature_radius']-c['armature_slot_depth']-c['shaft_radius'])
    check('armature.slot_pitch_margin',2*(c['armature_radius']-c['armature_slot_depth'])*math.sin(math.pi/c['armature_slot_count'])-c['armature_slot_width'])
    check('commutator.insulated_hub_wall',c['commutator_inner_radius']-c['shaft_radius'])
    check('commutator.segment_gap',c['commutator_gap_radians'])
    check('commutator.brush_axial_margin',(c['commutator_rear_z']-c['commutator_front_z']-c['brush_depth'])/2)
    check('rear_bearing.end_frame_containment',c['rear_end_z']-c['bearing_rear_z']-c['bearing_width']/2)
    check('armature.front_bearing_room',c['armature_front_z']-c['bearing_front_z']-c['bearing_width']/2)
    mount_z=a['mount_face_z']+a['port_gasket_thickness']
    check('shaft_to_shaft_axial_gap',mount_z+c['shaft_front_z']-a['shaft_rear_z'])
    check('coupling.accessory_round_shoulder_clearance',mount_z+c['coupling_front_z']-(a['shaft_rear_z']-.014),.0001)
    check('coupling.boss_radial_room',port['bore_radius']-c['coupling_radius'])
    check('coupling.case_axial_room',a['mount_face_z']+c['coupling_front_z']-(a['housing_split_z']+a['cover_gasket_thickness']+a['cover_thickness']+.005))
    check('coupling.generator_tang_radial_clearance',.00915-c['shaft_radius'])
    check('coupling.accessory_tang_radial_clearance',.01215-a['shaft_radius'])
    check('coupling.tang_flat_clearance',(c['coupling_socket_width']-.006)/2)
    check('coupling.generator_round_shoulder_clearance',c['shaft_front_z']+c['drive_tang_length']-c['coupling_rear_z'],.0001)
    check('coupling.central_torque_web',c['shaft_front_z']-.0002-(-.0308),.003)
    # All pads share the same rear-facing axis; test the generator's full casing
    # radius against the adjacent pad flange envelopes, not just its small flange.
    rp=a['input_teeth']*a['module']/2
    def centre(p):
        d=rp+p['teeth']*a['module']/2;t=math.radians(p['angle_degrees'])
        return d*math.cos(t),d*math.sin(t)
    x,y=centre(port)
    for other in a['ports']:
        if other['id']=='generator':continue
        ox,oy=centre(other)
        check('installation.'+other['id']+'.envelope_gap',math.hypot(x-ox,y-oy)-c['body_radius']-other['flange_radius'])
    return {'schema':1,'status':'PASS' if all(r['pass'] for r in checks) else 'FAIL',
            'scope':'Analytic mounting pattern, rotor spacing and tang-coupling envelopes only. No winding, native mesh, electrical output or visual acceptance.',
            'checks':checks,'failures':[r for r in checks if not r['pass']],
            'config_sha256':{p:hashlib.sha256((directory/p).read_bytes()).hexdigest() for p in ('generator.json','accessory.json')},
            'known_incomplete':c['known_incomplete']}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--route-output',type=Path)
    args=parser.parse_args();result=audit();args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:result[k] for k in ('status','scope','failures')}))
    if args.route_output:
        c=json.loads(Path(__file__).with_name('generator.json').read_text(encoding='utf-8'))
        routes=winding_route_review(c)
        args.route_output.parent.mkdir(parents=True,exist_ok=True)
        args.route_output.write_text(json.dumps(routes,indent=2)+'\n',encoding='utf-8')
        print(json.dumps({'winding_status':routes['status'],'self_status':routes['self_review']['status']}))
        if routes['status']!='PASS':raise SystemExit(1)
    raise SystemExit(0 if result['status']=='PASS' else 1)
