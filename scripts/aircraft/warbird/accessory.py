"""Separate castings, keyed gear drives and service parts for the rear gearbox.

Run only through the official Blender MCP after native ownership/scene inspection.
The four transit covers make unfinished accessory interfaces explicit. They are
not substitutes for the generator, pump or either detailed magneto.
"""
import math
from mathutils import Matrix
from . import geometry as g
from . import accessory_layout
from .timing import gear


def build(matrix=None):
    c = accessory_layout.load_config()
    layout = accessory_layout.audit(c)
    if layout['status'] != 'PASS':
        raise ValueError('Accessory dimensional contract failed: '+str(layout['failures']))
    root = matrix if matrix is not None else Matrix.Identity(4)
    aid = 'powerplant.accessory'
    g.assembly(aid, 'Rear accessory gearbox and drive pads', 'powerplant', root)

    def frame(p=(0, 0, 0), axis=(0, 0, 1)):
        return root @ g.frame(p, axis)

    def part(obj, suffix, label, material='polished_steel', requires=(),
             remove=(0, 0, 1), bevel=.0002, process='machined', connectors=()):
        g.register(obj, aid+'.'+suffix, aid, label, material, remove=remove,
                   requires=[aid+'.'+v for v in requires], process=process, connectors=connectors)
        if bevel:
            g.finish(obj, bevel)
        return obj

    def bore(obj, p, radius, length):
        return g.drill(obj, p, (0, 0, 1), radius, length, root)

    def ring(name, x, y, z, radius, length, inner, mat):
        return g.cylinder(name, radius, length, mat, frame((x, y, z)), inner=inner)

    def bolt(suffix, p, radius, length, requires=()):
        return g.fastener(aid+'.'+suffix, aid, frame(p), radius=radius, length=length,
                          requires=[aid+'.'+v for v in requires])

    def washer(suffix, p, radius, requires=()):
        return g.fastener(aid+'.'+suffix, aid, frame(p), radius=radius, kind='washer',
                          requires=[aid+'.'+v for v in requires])

    split = c['housing_split_z']
    gasket_t = c['cover_gasket_thickness']
    back = split + gasket_t + c['cover_thickness']
    # The front flange is reserved for the unfinished induction/rear-case joint.
    # The casting is hollow with a thick front bearing web and a real split face.
    body = g.lathe('_accessory_casting', [
        (0, c['mount_flange_radius']), (.010, c['mount_flange_radius']),
        (.028, .180), (.050, .255), (.057, c['housing_radius']),
        (split, c['housing_radius']), (split, c['chamber_radius']),
        (c['chamber_front_z'], c['chamber_radius']),
        (c['chamber_front_z'], .0351), (.042, .0351),
        (.034, c['mount_flange_inner']), (0, c['mount_flange_inner'])],
        'cast_alloy', root, 144)
    cover = ring('_accessory_cover', 0, 0, (split+gasket_t+back)/2,
                 c['housing_radius'], c['cover_thickness'], 0, 'cast_alloy')
    gasket = ring('_cover_gasket', 0, 0, split+gasket_t/2,
                  c['housing_radius']-.0004, gasket_t, c['chamber_radius']-.0004, 'gasket')
    cover_bolts = []
    for i in range(c['cover_bolt_count']):
        angle = math.tau*(i+.5)/c['cover_bolt_count']
        x, y = (c['cover_bolt_circle']*f(angle) for f in (math.cos, math.sin))
        suffix = f'cover_bolt.{i+1:02d}'
        cover_bolts.append(suffix)
        bore(cover, (x, y, back), c['cover_bolt_radius']*1.08, .040)
        bore(gasket, (x, y, split), c['cover_bolt_radius']*1.08, .006)
        bore(body, (x, y, split-.009), c['cover_bolt_radius']*.89, .018)
        washer(f'cover_washer.{i+1:02d}', (x, y, back+c['cover_washer_thickness']/2),
               c['cover_bolt_radius'], (suffix,))
        bolt(suffix, (x, y, back+c['cover_washer_thickness']), c['cover_bolt_radius'], .030)

    # A real front mounting pattern, with the mating induction case explicitly
    # outside this standalone candidate. No floating fictitious bolt receivers.
    mount_connectors = []
    for i in range(c['mount_bolt_count']):
        angle = math.tau*(i+.5)/c['mount_bolt_count']
        x, y = (c['mount_bolt_circle']*f(angle) for f in (math.cos, math.sin))
        bore(body, (x, y, .006), c['mount_bolt_radius']*1.08, .026)
        mount_connectors.append({'id': aid+f'.front_mount.{i+1:02d}',
                                 'kind': 'unresolved_external_mount_hole',
                                 'position_local': [x, y, 0], 'axis_local': [0, 0, -1],
                                 'mate': 'pending induction/rear-case casting'})

    # Coaxial crank-driven gear and supported input sleeve. The crankshaft
    # connection is intentionally pending the integrated induction section.
    bore(body, (0, 0, c['front_bearing_z']), .0351, .032)
    bore(cover, (0, 0, c['rear_bearing_z']), .0351, .026)
    input_r = .028
    shaft = g.cylinder('_input_sleeve', input_r, .204, 'polished_steel',
                       frame((0, 0, .030)), inner=.014)
    key_p = (input_r-.0003, 0, c['gear_z'])
    key_slot_size = (c['key_height']+.0002, c['key_width']+.0002, c['key_length']+.0004)
    g.boolean(shaft, g.box('_input_keyway', key_slot_size, matrix=frame(key_p)))
    part(shaft, 'input.sleeve', 'Crank-to-accessory input sleeve', requires=('input.gear', 'input.key'),
         remove=(0, 0, -1), connectors=({'id': aid+'.input.crank', 'kind': 'pending_crank_coupling',
                                       'position_local': [0, 0, -.072], 'axis_local': [0, 0, -1]},))
    main = gear('_input_gear', c['input_teeth'], c['module'], c['gear_width'],
                frame((0, 0, c['gear_z'])), inner=input_r+.0001,
                phase=math.radians(c['input_phase_degrees']))
    g.boolean(main, g.box('_input_gear_keyway', key_slot_size, matrix=frame(key_p)))
    part(main, 'input.gear', '72-tooth crank-driven accessory gear',
         requires=('input.thrust_washer',), bevel=.0001, process='hobbed steel')
    main['speed_ratio_to_input'] = 1.0
    part(g.box('_input_key', (c['key_height'], c['key_width'], c['key_length']),
               'polished_steel', frame(key_p)), 'input.key', 'Input gear parallel key',
         requires=('input.gear',), remove=(1, 0, 0), bevel=.00006)
    part(ring('_input_retainer', 0, 0, c['gear_z']+.0085, .035, .003, input_r+.0001,
              'polished_steel'), 'input.retainer', 'Input gear threaded retaining collar',
         requires=('cover',), bevel=.00012)
    part(ring('_input_thrust_washer', 0, 0, c['gear_z']+.0065, .0348, .001, input_r+.0001,
              'polished_steel'), 'input.thrust_washer', 'Input gear rear thrust washer',
         requires=('input.retainer',), bevel=.00005)
    part(ring('_input_spacer', 0, 0, .074, .0348, .018, input_r+.0001, 'polished_steel'),
         'input.spacer', 'Input gear front spacing sleeve', requires=('input.gear',), bevel=.0001)
    for tag, z in (('front', c['front_bearing_z']), ('rear', c['rear_bearing_z'])):
        part(ring('_input_bearing', 0, 0, z, .035, c['bearing_length'], input_r+.0001, 'bronze'),
             'input.bearing.'+tag, 'Input '+tag+' bearing bush', 'bronze',
             requires=('input.sleeve',), bevel=.00008, process='pressed bronze')

    blanks = []
    gears = ['input.gear']
    for p in layout['ports']:
        suffix = p['id']
        x, y = p['x'], p['y']
        blank_id = suffix+'.transit_cover'
        blanks.append(blank_id)
        bore(body, (x, y, c['front_bearing_z']), c['bearing_seat_radius'], .030)
        # Integral raised bosses contain recessed coupling space above the
        # rear bearing. Each flange has real matching cover/receiver holes.
        # Keep the overlap at the casting end, below the gasket mating plane.
        boss = ring('_accessory_drive_boss', x, y, (back+c['mount_face_z'])/2-.00015,
                    p['boss_radius'], c['mount_face_z']-back+.0003, 0, 'cast_alloy')
        g.boolean(cover, boss, 'UNION')
        flange = ring('_accessory_drive_flange', x, y, c['mount_face_z']-.005,
                      p['flange_radius'], .010, 0, 'cast_alloy')
        g.boolean(cover, flange, 'UNION')
        bore(cover, (x, y, c['rear_bearing_z']), c['bearing_seat_radius'], .034)
        cavity_start = back+.005
        bore(cover, (x, y, (cavity_start+c['mount_face_z']+.002)/2),
             p['bore_radius'], c['mount_face_z']+.002-cavity_start)
        top = c['mount_face_z']+c['port_gasket_thickness']
        blank = ring('_transit_cover', x, y, top+c['blank_thickness']/2,
                     p['flange_radius'], c['blank_thickness'], 0, 'black_enamel')
        seal = ring('_port_gasket', x, y, c['mount_face_z']+c['port_gasket_thickness']/2,
                    p['flange_radius']-.0003, c['port_gasket_thickness'], p['bore_radius'], 'gasket')
        bolts = []
        for i in range(p['bolt_count']):
            angle = math.tau*i/p['bolt_count']
            bx = x+p['bolt_circle']*math.cos(angle)
            by = y+p['bolt_circle']*math.sin(angle)
            bid = suffix+f'.blank_bolt.{i+1}'
            bolts.append(bid)
            bore(cover, (bx, by, c['mount_face_z']-.005), c['port_bolt_radius']*.89, .010)
            for obj in (blank, seal):
                bore(obj, (bx, by, top), c['port_bolt_radius']*1.08, .020)
            washer(suffix+f'.blank_washer.{i+1}',
                   (bx, by, top+c['blank_thickness']+c['blank_washer_thickness']/2),
                   c['port_bolt_radius'], (bid,))
            bolt(bid, (bx, by, top+c['blank_thickness']+c['blank_washer_thickness']),
                 c['port_bolt_radius'], .013)
        part(blank, blank_id, p['label']+' removable transit cover', 'black_enamel',
             requires=bolts, bevel=.0003, process='formed protective plate')
        part(seal, suffix+'.gasket', p['label']+' flange gasket', 'gasket',
             requires=(blank_id,), bevel=0, process='cut gasket')

        shaft = ring('_accessory_shaft', x, y, (c['shaft_front_z']+c['shaft_rear_z'])/2,
                     c['shaft_radius'], c['shaft_rear_z']-c['shaft_front_z'], 0, 'polished_steel')
        kp = (x+c['shaft_radius']-.0003, y, c['gear_z'])
        g.boolean(shaft, g.box('_output_keyway', key_slot_size, matrix=frame(kp)))
        # Actual screwdriver-style output dog, for a separate coupling to seat on.
        for sign in (-1, 1):
            g.boolean(shaft, g.box('_output_dog_flat', (.030, .012, .016),
                                  matrix=frame((x, y+sign*.009, c['shaft_rear_z']-.006))))
        part(shaft, suffix+'.shaft', p['label']+' keyed shaft and coupling tang',
             requires=(suffix+'.gear', suffix+'.key'), bevel=.00012,
             connectors=({'id': aid+'.'+suffix+'.output', 'kind': 'accessory_drive_tang',
                          'position_local': [x, y, c['shaft_rear_z']], 'axis_local': [0, 0, 1],
                          'speed_ratio_to_input': p['speed_ratio'], 'mate': 'pending accessory coupling'},))
        driven = gear('_accessory_gear', p['teeth'], c['module'], c['gear_width'],
                      frame((x, y, c['gear_z'])), inner=c['gear_bore_radius'], phase=p['phase'])
        g.boolean(driven, g.box('_driven_keyway', key_slot_size, matrix=frame(kp)))
        gear_id = suffix+'.gear'
        gears.append(gear_id)
        part(driven, gear_id, p['label']+f" {p['teeth']}-tooth gear",
             requires=(suffix+'.thrust_washer',), bevel=.0001, process='hobbed steel')
        driven['speed_ratio_to_input'] = p['speed_ratio']
        part(g.box('_output_key', (c['key_height'], c['key_width'], c['key_length']),
                   'polished_steel', frame(kp)), suffix+'.key', p['label']+' parallel key',
             requires=(gear_id,), remove=(1, 0, 0), bevel=.00005)
        part(ring('_output_retainer', x, y, c['gear_z']+.0085, .019, .003,
                  c['shaft_radius']+.0001, 'polished_steel'), suffix+'.retainer',
             p['label']+' threaded retaining collar', requires=('cover',), bevel=.00012)
        part(ring('_output_thrust_washer', x, y, c['gear_z']+.0065, .0188, .001,
                  c['shaft_radius']+.0001, 'polished_steel'), suffix+'.thrust_washer',
             p['label']+' rear thrust washer', requires=(suffix+'.retainer',), bevel=.00005)
        part(ring('_output_spacer', x, y, .074, .019, .018, c['shaft_radius']+.0001,
                  'polished_steel'), suffix+'.spacer', p['label']+' front spacing sleeve',
             requires=(gear_id,), bevel=.0001)
        for tag, z in (('front', c['front_bearing_z']), ('rear', c['rear_bearing_z'])):
            part(ring('_output_bearing', x, y, z, c['bearing_outer_radius'],
                      c['bearing_length'], c['bearing_inner_radius'], 'bronze'),
                 suffix+'.bearing.'+tag, p['label']+' '+tag+' bearing bush', 'bronze',
                 requires=(suffix+'.shaft',), bevel=.00008, process='pressed bronze')

    part(body, 'housing', 'Accessory case casting with front bearing web', 'cast_alloy',
         requires=['cover', *gears], remove=(0, 0, -1), bevel=.0007,
         process='cast and bored', connectors=mount_connectors)
    part(cover, 'cover', 'Accessory rear cover and integral mounting pads', 'cast_alloy',
         requires=[*cover_bolts, *blanks], bevel=.0006, process='cast and machined')
    part(gasket, 'cover_gasket', 'Accessory case split gasket', 'gasket',
         requires=('cover',), bevel=0, process='cut gasket')
    return {'assembly': aid, 'design': c['design'], 'analytic_review': layout,
            'proposed_engine_origin': c['engine_origin'], 'known_incomplete': c['scope_limits']}
