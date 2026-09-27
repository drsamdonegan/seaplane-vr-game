"""Blender-side structural inspection; findings do not substitute for image review."""
import json
import math
from pathlib import Path
import bpy
import bmesh
from mathutils import Matrix, Vector


def audit(path):
    parts={o.get('part_id'):o for o in bpy.data.objects if o.type=='MESH' and o.get('part_id')}
    issues=[];rows=[]
    if len(parts)!=len([o for o in bpy.data.objects if o.get('part_id')]):
        issues.append('Duplicate part IDs')
    graph={pid:json.loads(obj.get('remove_after','[]')) for pid,obj in parts.items()}
    visiting=set();visited=set()
    def visit(pid,trail):
        if pid in visiting:
            issues.append('Removal cycle: '+' -> '.join(trail+[pid]));return
        if pid in visited or pid not in graph:return
        visiting.add(pid)
        for dep in graph[pid]:visit(dep,trail+[pid])
        visiting.remove(pid);visited.add(pid)
    for pid in graph:visit(pid,[])
    for pid,obj in sorted(parts.items()):
        bm=bmesh.new();bm.from_mesh(obj.data)
        boundary=sum(e.is_boundary for e in bm.edges)
        nonmanifold=sum(not e.is_manifold for e in bm.edges)
        volume=bm.calc_volume(signed=True)
        degenerate=sum(f.calc_area()<1e-13 for f in bm.faces)
        finite=all(math.isfinite(v) for vert in bm.verts for v in vert.co)
        bm.free()
        raw=list(obj.get('assembled_matrix',[]))
        stored=Matrix([raw[i:i+4] for i in range(0,16,4)]) if len(raw)==16 else None
        transform_delta=max(abs(obj.matrix_world[i][j]-stored[i][j]) for i in range(4) for j in range(4)) if stored else None
        row={'id':pid,'boundary_edges':boundary,'nonmanifold_edges':nonmanifold,
             'degenerate_faces':degenerate,'volume_m3':volume,'finite':finite,
             'assembled_transform_error':transform_delta}
        direction=Vector(obj.get('removal_vector_local',(0,0,0)))
        row['removal_direction_length']=direction.length
        if abs(direction.length-1)>1e-5:issues.append(pid+': invalid removal direction')
        rows.append(row)
        if nonmanifold or not finite or volume<=0 or transform_delta is None or transform_delta>1e-6:
            issues.append(pid+': geometry or transform requires review')
    missing=sorted({d for ds in graph.values() for d in ds if d not in parts})
    payload={'file':bpy.data.filepath,'part_count':len(parts),'issues':issues,
             'missing_dependencies':missing,
             'parts':rows,'status':'PASS' if not issues and not missing else 'REVIEW_REQUIRED',
             'scope':'Solid geometry, identifiers, removal graph and saved assembled transforms only; not appearance or assembly clearance acceptance'}
    Path(path).write_text(json.dumps(payload,indent=2),encoding='utf-8')
    return {k:v for k,v in payload.items() if k!='parts'}


def engine_layout(config,path):
    """Check dimensional/ratio contracts independently of mesh appearance."""
    c=config;cy=c['cylinder'];t=c['timing']
    radial_pitch=c['cylinder_base_radius']*math.tan(math.pi/c['cylinders'])
    module=t['module']
    external_distance=(t['crank_teeth']+t['idler_teeth'])*module/2
    internal_distance=(t['cam_teeth']-t['idler_pinion_teeth'])*module/2
    ratio=-(t['crank_teeth']/t['idler_teeth'])*(t['idler_pinion_teeth']/t['cam_teeth'])
    checks={
        'adjacent_base_flange_clearance_m':radial_pitch-cy['flange_radius'],
        'stud_bore_to_spigot_clearance_m':cy['flange_bolt_circle']-cy['flange_bolt_radius']*1.08-(cy['barrel_wall_radius']+.0004),
        'external_mesh_centre_error_m':abs(external_distance-t['idler_centre_radius']),
        'internal_mesh_centre_error_m':abs(internal_distance-t['idler_centre_radius']),
        'cam_speed_ratio':ratio,
        'ratio_error':abs(ratio-t['ratio'])}
    failures=[]
    for key,value in checks.items():
        if 'clearance' in key and value<=0:failures.append(key)
        if 'error' in key and value>1e-8:failures.append(key)
    result={'checks':checks,'failures':failures,'status':'PASS' if not failures else 'FAIL',
            'scope':'Named flange/stud clearance and gear pitch/ratio contracts only. Not a collision, manufacturing or motion acceptance.'}
    Path(path).write_text(json.dumps(result,indent=2),encoding='utf-8')
    return result


def mechanism_placement(config,path):
    """Check actual native joint centres and independently addressable cylinders."""
    from . import mechanism
    parts={o['part_id']:o for o in bpy.data.objects if o.type=='MESH' and o.get('part_id')}
    _,_,_,positions=mechanism.positions(config)
    rows=[];failures=[]
    for rec in positions:
        number=rec['number'];prefix=f'powerplant.cylinder.{number:02d}'
        pin=parts[prefix+'.piston_pin']
        bush_id=('powerplant.rotating.master_small_bushing' if number==1 else
                 f'powerplant.rotating.articulated_rod.{number:02d}.bushing.small')
        bush=parts[bush_id]
        row={'cylinder':number,
             'pin_to_solved_joint_m':(pin.matrix_world.translation-rec['pin']).length,
             'pin_to_rod_bushing_m':(pin.matrix_world.translation-bush.matrix_world.translation).length,
             'pin_axis_dot_crank_axis':abs((pin.matrix_world.to_3x3()@Vector((0,0,1))).normalized().x)}
        if max(row['pin_to_solved_joint_m'],row['pin_to_rod_bushing_m'])>2e-6 or row['pin_axis_dot_crank_axis']<.99999:
            failures.append(f'Cylinder {number} piston-pin joint mismatch')
        rows.append(row)
    instances=[]
    for pid,obj in parts.items():
        tid=obj.get('shared_geometry_template_id')
        if not tid:continue
        source=parts.get(tid)
        valid=source is not None and source!=obj and obj.data==source.data
        instances.append({'id':pid,'template':tid,'separate_object_shared_mesh':valid})
        if not valid:failures.append(pid+': invalid cylinder geometry instance')
    expected=sum(pid.startswith('powerplant.cylinder.01.') for pid in parts)*(config['cylinders']-1)
    if len(instances)!=expected:failures.append(f'Expected {expected} separately addressable cylinder instances')
    result={'joint_centres':rows,'instance_count':len(instances),'instances':instances,
            'failures':failures,'status':'PASS' if not failures else 'FAIL',
            'scope':'Actual assembled piston-pin/bushing centres and cylinder object identities only; no full-motion or collision acceptance.'}
    Path(path).write_text(json.dumps(result,indent=2),encoding='utf-8')
    return {k:v for k,v in result.items() if k!='instances'}


def mechanism_surface_clearance(config,path):
    """Flag triangle crossings at specific interfaces meant to remain separate.

    This is an assembled-pose surface test, not volumetric containment or a full
    motion sweep. Interference counts locate defects; they are not penetrations.
    """
    t='powerplant.timing.';r='powerplant.rotating.'
    pairs=[(t+'crank_pinion',t+'compound_idler'),(t+'compound_idler',t+'cam_ring'),
           (t+'cam_ring',t+'cam_carrier'),(t+'cam_ring',t+'cam_bearing'),
           (t+'cam_carrier',t+'compound_idler'),(t+'cam_carrier',t+'idler_retainer'),
           (t+'cam_carrier',t+'idler_shaft'),
           (r+'crank.front',r+'master_rod'),(r+'crank.rear',r+'master_rod')]
    for i in range(1,config['cylinders']+1):
        for valve in ('intake','exhaust'):
            pairs.append((t+'cam_ring',t+f'tappet.{i:02d}.{valve}.roller'))
        rod=r+('master_rod' if i==1 else f'articulated_rod.{i:02d}')
        for sign in ('front','rear'):pairs.append((r+'counterweight.'+sign,rod))
    return surface_pairs(pairs,path)


def surface_pairs(pairs,path):
    """Evaluated triangle-crossing evidence for an explicitly named set of pairs."""
    from mathutils.bvhtree import BVHTree
    parts={o['part_id']:o for o in bpy.data.objects if o.type=='MESH' and o.get('part_id')}
    cache={};depsgraph=bpy.context.evaluated_depsgraph_get()
    def tree(pid):
        if pid not in cache:
            obj=parts[pid];evaluated=obj.evaluated_get(depsgraph);mesh=evaluated.to_mesh()
            mesh.calc_loop_triangles()
            cache[pid]=BVHTree.FromPolygons([obj.matrix_world@v.co for v in mesh.vertices],
                [tuple(tri.vertices) for tri in mesh.loop_triangles],all_triangles=True,epsilon=0)
            evaluated.to_mesh_clear()
        return cache[pid]
    rows=[]
    for a,b in pairs:
        crossings=len(tree(a).overlap(tree(b)))
        rows.append({'a':a,'b':b,'triangle_crossings':crossings})
    failures=[row for row in rows if row['triangle_crossings']]
    result={'pairs':rows,'failures':failures,'status':'PASS' if not failures else 'REVIEW_REQUIRED',
            'scope':'Selected evaluated-mesh surface pairs at the current assembled pose only; no containment, service access or full-motion acceptance.'}
    Path(path).write_text(json.dumps(result,indent=2),encoding='utf-8')
    return {k:v for k,v in result.items() if k!='pairs'}


def accessory_clearance(path):
    """Actual evaluated gear/key/bearing/casting surface checks, after MCP build."""
    from . import accessory_layout
    prefix='powerplant.accessory.'
    names=['input']+[p['id'] for p in accessory_layout.load_config()['ports']]
    pairs=[]
    for name in names:
        shaft=name+('.sleeve' if name=='input' else '.shaft')
        for bearing in ('bearing.front','bearing.rear'):
            pairs.append((prefix+shaft,prefix+name+'.'+bearing))
        for other in ('housing','cover'):
            pairs.append((prefix+name+'.gear',prefix+other))
        pairs.append((prefix+name+'.key',prefix+name+'.gear'))
        pairs.append((prefix+name+'.key',prefix+shaft))
    for name in names[1:]:
        pairs.append((prefix+'input.gear',prefix+name+'.gear'))
    for i,a in enumerate(names[1:]):
        for b in names[i+2:]:pairs.append((prefix+a+'.gear',prefix+b+'.gear'))
    return surface_pairs(pairs,path)


def generator_clearance(path):
    """Selected actual surfaces, including every distinct representative coil pair."""
    from . import generator
    c=generator.load_config();aid='powerplant.electrical.generator.'
    pairs=[('shaft','bearing.front'),('shaft','bearing.rear'),('shaft','drive_coupling')]
    for i in range(c['pole_count']):
        p=f'field.{i+1}'
        pairs.extend([('armature.core',p+'.pole'),(p+'.pole',p+'.winding'),
                      (p+'.former',p+'.winding'),(p+'.wrap',p+'.winding')])
    n=c['armature_slot_count']
    for i in range(n):
        coil=f'armature.coil.{i+1:02d}'
        pairs.append((coil,'armature.core'))
        for slot in (i+1,(i+c['coil_pitch_slots'])%n+1):
            pairs.extend([(coil,f'armature.slot.{slot:02d}.liner'),(coil,f'armature.slot.{slot:02d}.wedge')])
        pairs.append((f'commutator.bar.{i+1:02d}',f'commutator.bar.{(i+1)%n+1:02d}'))
        for j in range(i+1,n):pairs.append((coil,f'armature.coil.{j+1:02d}'))
    return surface_pairs([(aid+a,aid+b) for a,b in pairs],path)


def oil_pump_clearance(path):
    """Gear chambers, keyed shafts, supports and relief cartridge surfaces."""
    aid='powerplant.lubrication.oil_pump.'
    pairs=[('drive_shaft','drive_coupling'),('drive_shaft','drive_seal'),
           ('relief.seat','relief.ball'),('relief.ball','relief.cup'),
           ('relief.cup','relief.spring'),('relief.spring','relief.cap')]
    for plate in ('front','separator','rear'):
        pairs.extend([('drive_shaft','bearing.'+plate),('bearing.'+plate,'plate.'+plate),
                      ('idler_spindle','plate.'+plate)])
    for name in ('drive','idler'):
        shaft='drive_shaft' if name=='drive' else 'idler_spindle'
        pairs.extend([(shaft,name+'.clip'),(shaft,name+'.washer')])
    for stage,plates in [('pressure',('front','separator')),('scavenge',('separator','rear'))]:
        pairs.extend([(stage+'.gear.drive',stage+'.gear.idler'),(stage+'.key',stage+'.gear.drive'),
                      (stage+'.key','drive_shaft'),(stage+'.idler_bush','idler_spindle'),
                      (stage+'.idler_bush',stage+'.gear.idler')])
        for which in ('drive','idler'):
            pid=stage+'.gear.'+which
            pairs.append((pid,'body.'+stage))
            for plate in plates:pairs.append((pid,'plate.'+plate))
        for port in ('inlet','outlet'):
            pairs.append((stage+'.port.'+port,'body.'+stage))
    for part in ('seat','ball','cup','spring','cap'):
        pairs.append(('relief.'+part,'body.pressure'))
    surface_pairs([(aid+a,aid+b) for a,b in pairs],path)
    # Washer/casting faces intentionally touch. BVH overlap counts coplanar
    # triangles as crossings, so verify their disjoint half-spaces and actual
    # contact plane instead of creating an artificial gap just to pass that test.
    payload=json.loads(Path(path).read_text(encoding='utf-8'))
    parts={o['part_id']:o for o in bpy.data.objects if o.get('part_id')}
    basis=bpy.data.objects[aid[:-1]].matrix_world.inverted()
    deps=bpy.context.evaluated_depsgraph_get()
    def projected(pid,sign):
        obj=parts[aid+pid];evaluated=obj.evaluated_get(deps);mesh=evaluated.to_mesh()
        values=[sign*(basis@obj.matrix_world@v.co).y for v in mesh.vertices]
        evaluated.to_mesh_clear();return values
    contacts=[]
    for stage in ('pressure','scavenge'):
        for port,sign in (('inlet',-1),('outlet',1)):
            gap=min(projected(stage+'.port.'+port+'.washer',sign))-max(projected('body.'+stage,sign))
            contacts.append({'washer':aid+stage+'.port.'+port+'.washer','casting':aid+'body.'+stage,
                             'separating_plane_gap_m':gap,'pass':-.0000001<=gap<=.000001})
    payload['mating_contacts']=contacts
    if not all(r['pass'] for r in contacts):payload['status']='REVIEW_REQUIRED'
    Path(path).write_text(json.dumps(payload,indent=2),encoding='utf-8')
    return {k:v for k,v in payload.items() if k!='pairs'}


def oil_pump_mount_clearance(path):
    """Actual mounted drive/casting surfaces plus the flange-gasket contact plane."""
    a='powerplant.accessory.';p='powerplant.lubrication.oil_pump.'
    pairs=[(p+'drive_coupling',a+'oil_pump.shaft'),(p+'drive_coupling',a+'cover'),
           (p+'drive_shaft',a+'oil_pump.shaft'),(p+'drive_shaft',a+'cover'),
           (p+'plate.front',a+'cover')]
    objects={o['part_id']:o for o in bpy.data.objects if o.get('part_id')}
    for pid in objects:
        if pid.startswith(p):
            for port in ('magneto_left','magneto_right','generator'):
                if a+port+'.transit_cover' in objects:
                    pairs.append((pid,a+port+'.transit_cover'))
    for i in range(1,5):pairs.append((p+f'mount_bolt.{i}',p+'plate.front'))
    surface_pairs(pairs,path)
    payload=json.loads(Path(path).read_text(encoding='utf-8'))
    deps=bpy.context.evaluated_depsgraph_get()
    basis=bpy.data.objects[p[:-1]].matrix_world.inverted()
    def zs(pid):
        obj=objects[pid];ev=obj.evaluated_get(deps);mesh=ev.to_mesh()
        values=[(basis@obj.matrix_world@v.co).z for v in mesh.vertices];ev.to_mesh_clear();return values
    gap=min(zs(p+'plate.front'))-max(zs(a+'oil_pump.gasket'))
    shaft_gap=min(zs(p+'drive_shaft'))-max(zs(a+'oil_pump.shaft'))
    payload['mount_face_gap_m']=gap;payload['shaft_end_gap_m']=shaft_gap
    payload['mount_contact_pass']=-1e-7<=gap<=1e-6 and shaft_gap>.001
    if not payload['mount_contact_pass']:payload['status']='REVIEW_REQUIRED'
    Path(path).write_text(json.dumps(payload,indent=2),encoding='utf-8')
    return {k:v for k,v in payload.items() if k!='pairs'}


def generator_mount_clearance(path):
    """Generator interface, neighbouring modules and flange contact at rest."""
    a='powerplant.accessory.';p='powerplant.electrical.generator.'
    objects={o['part_id']:o for o in bpy.data.objects if o.get('part_id')}
    pairs=[(p+'drive_coupling',a+'generator.shaft'),(p+'drive_coupling',a+'cover'),
           (p+'shaft',a+'generator.shaft'),(p+'shaft',a+'cover'),(p+'end.front',a+'cover')]
    neighbours=[pid for pid in objects if pid.startswith('powerplant.lubrication.oil_pump.') or
                pid in (a+'magneto_left.transit_cover',a+'magneto_right.transit_cover')]
    pairs.extend((pid,other) for pid in objects if pid.startswith(p) for other in neighbours)
    for i in range(1,5):pairs.append((p+f'mount_bolt.{i}',p+'end.front'))
    surface_pairs(pairs,path)
    payload=json.loads(Path(path).read_text(encoding='utf-8'))
    deps=bpy.context.evaluated_depsgraph_get()
    basis=bpy.data.objects[p[:-1]].matrix_world.inverted()
    def zs(pid):
        obj=objects[pid];ev=obj.evaluated_get(deps);mesh=ev.to_mesh()
        values=[(basis@obj.matrix_world@v.co).z for v in mesh.vertices];ev.to_mesh_clear();return values
    gap=min(zs(p+'end.front'))-max(zs(a+'generator.gasket'))
    shaft_gap=min(zs(p+'shaft'))-max(zs(a+'generator.shaft'))
    payload.update(mount_face_gap_m=gap,shaft_end_gap_m=shaft_gap,
                   mount_contact_pass=-1e-7<=gap<=1e-6 and shaft_gap>.001)
    if not payload['mount_contact_pass']:payload['status']='REVIEW_REQUIRED'
    Path(path).write_text(json.dumps(payload,indent=2),encoding='utf-8')
    return {k:v for k,v in payload.items() if k!='pairs'}


def generator_service_samples(path):
    """Sample axial bolt withdrawal and whole-generator detachment without editing poses."""
    from mathutils.bvhtree import BVHTree
    from . import generator
    objects={o['part_id']:o for o in bpy.data.objects if o.get('part_id')}
    deps=bpy.context.evaluated_depsgraph_get();meshes={};bounds={};trees={}
    for pid,obj in objects.items():
        ev=obj.evaluated_get(deps);mesh=ev.to_mesh();mesh.calc_loop_triangles()
        vertices=[obj.matrix_world@v.co for v in mesh.vertices]
        meshes[pid]=(vertices,[tuple(t.vertices) for t in mesh.loop_triangles])
        bounds[pid]=([min(v[i] for v in vertices) for i in range(3)],
                     [max(v[i] for v in vertices) for i in range(3)])
        ev.to_mesh_clear()
    prefix='powerplant.electrical.generator.'
    direction=bpy.data.objects[prefix[:-1]].matrix_world.to_3x3().col[2].normalized()
    moving=[pid for pid in objects if pid.startswith(prefix)]
    others=[pid for pid in objects if not pid.startswith(prefix)]
    bolts=[pid for pid in moving if '.mount_bolt.' in pid]
    rows=[];failures=[]
    def compare(pid,other,offset):
        lo,hi=bounds[pid];olo,ohi=bounds[other]
        if any(hi[i]+direction[i]*offset<olo[i] or
               lo[i]+direction[i]*offset>ohi[i] for i in range(3)):
            return 0,False
        for name,z in ((pid,offset),(other,0)):
            key=(name,z)
            if key not in trees:
                verts,tris=meshes[name]
                trees[key]=BVHTree.FromPolygons([v+direction*z for v in verts],tris,all_triangles=True,epsilon=0)
        return len(trees[(pid,offset)].overlap(trees[(other,0)])),True
    jobs=[('mount_bolt_withdrawal',bolts,[pid for pid in moving if '.mount_bolt.' not in pid and '.mount_washer.' not in pid],
           [.001,.005,.015,.025,.050,.100,.200,.300]),
          ('generator_detachment',[pid for pid in moving if '.mount_bolt.' not in pid],others,
           [.0005,.002,.005,.010,.020,.040,.080,.160,.300])]
    for name,group,stationary,offsets in jobs:
        for offset in offsets:
            tested=0;overlap_candidates=0;crossings=0
            for pid in group:
                for other in stationary:
                    n,candidate=compare(pid,other,offset);tested+=1;overlap_candidates+=candidate;crossings+=n
                    if n:failures.append({'operation':name,'offset_m':offset,'a':pid,'b':other,'triangle_crossings':n})
            rows.append({'operation':name,'offset_m':offset,'pairs':tested,
                         'overlap_candidates':overlap_candidates,'triangle_crossings':crossings})
    c=generator.load_config();assembly=bpy.data.objects[prefix[:-1]]
    origin=assembly.matrix_world.translation
    # An 8 mm radius socket passes the casing at the widened bolt circle.
    # The analytical envelope complements mesh samples; no hand/ratchet is modeled.
    socket_gap=c['mount_bolt_circle']-c['mount_socket_radius']-c['body_radius']
    result={'status':'PASS' if not failures and socket_gap>0 else 'REVIEW_REQUIRED',
            'samples':rows,'failures':failures,'socket_to_casing_nominal_gap_m':socket_gap,
            'mount_origin':list(origin),
            'scope':'Discrete axial poses only. Thread engagement and initial washer contact are excluded from bolt withdrawal checks; no continuous sweep, containment, full tool/hand access or operating acceptance.'}
    Path(path).write_text(json.dumps(result,indent=2),encoding='utf-8')
    return result


def rear_joint_clearance(path):
    """Selected actual joint surfaces and front/rear gasket seating planes."""
    p='powerplant.rear_joint.';crank='powerplant.rotating.crank.rear';sleeve='powerplant.accessory.input.sleeve'
    objects={o['part_id']:o for o in bpy.data.objects if o.get('part_id')}
    pairs=[(p+'coupling',crank),(p+'coupling',sleeve),(p+'coupling',p+'housing'),
           (p+'coupling',p+'cover'),(p+'key.crank',crank),(p+'key.crank',p+'coupling'),
           (p+'key.accessory',sleeve),(p+'key.accessory',p+'coupling'),
           (p+'seal.front',crank),(p+'seal.front',p+'housing'),
           (p+'seal.rear',sleeve),(p+'seal.rear',p+'cover'),
           (p+'housing',p+'cover'),(p+'cover','powerplant.accessory.housing')]
    core=[pid for pid in objects if pid.startswith(('powerplant.cylinder.','powerplant.crankcase.','powerplant.timing.','powerplant.rotating.'))]
    for casting in ('housing','cover'):
        pairs.extend((p+casting,pid) for pid in core)
    for i in range(12):
        pairs.append((p+f'front_bolt.{i+1:02d}',p+'housing'))
        pairs.append((p+f'accessory_nut.{i+1:02d}','powerplant.accessory.housing'))
        pairs.append((p+f'accessory_stud.{i+1:02d}','powerplant.accessory.housing'))
    for i in range(18):pairs.append((p+f'cover_bolt.{i+1:02d}',p+'cover'))
    surface_pairs(pairs,path)
    payload=json.loads(Path(path).read_text(encoding='utf-8'))
    basis=bpy.data.objects[p[:-1]].matrix_world.inverted();deps=bpy.context.evaluated_depsgraph_get()
    def zs(pid):
        obj=objects[pid];ev=obj.evaluated_get(deps);mesh=ev.to_mesh()
        values=[(basis@obj.matrix_world@v.co).z for v in mesh.vertices]
        ev.to_mesh_clear();return values
    contacts=[]
    for name,a,b in [('crankcase_to_gasket','powerplant.crankcase.rear',p+'crank_gasket'),
                     ('gasket_to_front',p+'crank_gasket',p+'housing'),
                     ('front_to_outer_gasket',p+'housing',p+'outer_gasket'),
                     ('outer_gasket_to_cover',p+'outer_gasket',p+'cover'),
                     ('cover_to_accessory_gasket',p+'cover',p+'accessory_gasket'),
                     ('gasket_to_accessory',p+'accessory_gasket','powerplant.accessory.housing')]:
        gap=min(zs(b))-max(zs(a));contacts.append({'name':name,'gap_m':gap,'pass':-1e-7<=gap<=1e-6})
    payload['contacts']=contacts
    payload['shaft_end_gap_m']=min(zs(sleeve))-max(zs(crank))
    if not all(r['pass'] for r in contacts) or payload['shaft_end_gap_m']<.027:
        payload['status']='REVIEW_REQUIRED'
    payload['scope']+=' Thread-flank contact is excluded; gasket-plane checks are listed separately. No continuous service-path or fluid-system acceptance.'
    Path(path).write_text(json.dumps(payload,indent=2),encoding='utf-8')
    return {k:v for k,v in payload.items() if k!='pairs'}


def magneto_clearance(path,side='left'):
    aid='powerplant.ignition.magneto.'+side+'.'
    pairs=[('pinion','distributor_gear'),('rotor','coil.core'),('rotor','housing'),
           ('coil.primary','coil.bobbin'),('coil.secondary','coil.primary'),
           ('coil.wrap','coil.secondary'),('coil.wrap','housing'),
           ('distributor.finger','distributor.shaft'),('distributor.finger','distributor.cap'),
           ('distributor.rotor','distributor.cap'),('distributor.brush','distributor.shaft'),
           ('condenser.can','breaker.plate'),('condenser.clamp','condenser.can'),
           ('breaker.cover','condenser.can'),('breaker.cover','distributor.cap'),
           ('gear_cover','distributor_gear'),('gear_cover','pinion'),
           ('bearing_plate','distributor_gear'),('bearing_plate','pinion')]
    for i in range(1,10):pairs.append(('distributor.finger',f'terminal.{i:02d}'))
    if bpy.data.objects.get(aid+'impulse.body'):
        pairs.extend([('impulse.body','impulse.cam'),('impulse.body','impulse.spring'),
                      ('impulse.cam','impulse.spring'),('shaft','impulse.body')])
        for i in (1,2):
            pairs.extend([('impulse.body',f'impulse.flyweight.{i}'),
                          ('impulse.cam',f'impulse.flyweight.{i}'),
                          (f'impulse.flyweight.{i}',f'impulse.stop_pin.{i}')])
    return surface_pairs([(aid+a,aid+b) for a,b in pairs],path)
