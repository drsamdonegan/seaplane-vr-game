"""Service-separated pressure/scavenge gear pump, authored through Blender MCP."""
import math
from mathutils import Matrix, Vector
from . import geometry as g
from . import oil_pump_layout
from .timing import gear


def build(matrix=None):
    c=oil_pump_layout.load_config();root=matrix if matrix is not None else Matrix.Identity(4)
    aid='powerplant.lubrication.oil_pump'
    g.assembly(aid,'Two-stage pressure and scavenge oil pump','powerplant',root)
    def frame(p=(0,0,0),axis=(0,0,1)):return root@g.frame(p,axis)
    def part(obj,name,label,material='polished_steel',requires=(),axis=(0,0,1),bevel=.00015,process='machined',connectors=()):
        g.register(obj,aid+'.'+name,aid,label,material,remove=axis,
                   requires=[aid+'.'+x for x in requires],process=process,connectors=connectors)
        if bevel:g.finish(obj,bevel)
        return obj
    def bore(obj,p,r,length,axis=(0,0,1)):return g.drill(obj,p,axis,r,length,root)
    def axial(name,r,x,y,z0,z1,inner=0,mat='polished_steel'):
        return g.cylinder(name,r,z1-z0,mat,frame((x,y,(z0+z1)/2)),inner=inner)
    def casting(name,z0,z1,mat='cast_alloy'):
        return g.rounded_plate(name,c['body_width'],c['body_depth'],z1-z0,c['body_corner'],mat,
                               frame((c['body_center_x'],0,(z0+z1)/2)))
    def chamber(obj,z0,z1):
        for x,y in c['gear_centres']:bore(obj,(x,y,(z0+z1)/2),c['cavity_radius'],z1-z0+.004)
    def bolt(name,p,r=.0025,length=.080,axis=(0,0,1),requires=()):
        return g.fastener(aid+'.'+name,aid,frame(p,axis),radius=r,length=length,
                          requires=[aid+'.'+x for x in requires])
    def ball(name,centre,r):
        profile=[(r*math.cos(math.pi*i/32),r*math.sin(math.pi*i/32)) for i in range(33)]
        obj=g.clean_mesh(g.lathe(name,profile,'polished_steel',frame(centre,(1,0,0)),64))
        for polygon in obj.data.polygons:polygon.use_smooth=True
        return obj

    front=casting('_pump_drive_frame',*c['front_z'])
    neck=g.lathe('_pump_mount_neck',[(0,c['flange_radius']),(.006,c['flange_radius']),
               (.006,c['flange_flat_inner_radius']),(.009,.030),(.028,.030),
               (.028,.0101),(.017,.0101),(.017,.0121),(.009,.0121),(.009,.0101),(0,.0101)],
               'cast_alloy',root,96)
    g.boolean(front,neck,'UNION')
    separator=casting('_pump_separator',*c['separator_z'],'machined_alloy')
    rear=casting('_pump_rear_cover',*c['rear_z'])
    plates={'front':front,'separator':separator,'rear':rear}
    ranges={'front':c['front_z'],'separator':c['separator_z'],'rear':c['rear_z']}
    bolt_ids=[f'cover_bolt.{i+1:02d}' for i in range(len(c['cover_bolts']))]
    # Bored supports in all three plates; idler spindle is stationary.
    for tag,obj in plates.items():
        z0,z1=ranges[tag];mid=(z0+z1)/2
        bore(obj,(0,0,mid),.0101,z1-z0+.006)
        bore(obj,(.040,0,mid),.0061,z1-z0+.006)
        for x,y in c['cover_bolts']:bore(obj,(x,y,mid),.0022 if tag=='front' else .0027,z1-z0+.004)
        bearing=axial('_pump_drive_bush',.010,0,0,z0+.0002,z1-.0002,.0071,'bronze')
        part(bearing,'bearing.'+tag,tag.title()+' drive-shaft bearing bush','bronze',requires=('plate.'+tag,),bevel=.00006)

    mounts=[]
    for i in range(4):
        a=math.tau*i/4;x=c['mount_bolt_circle']*math.cos(a);y=c['mount_bolt_circle']*math.sin(a)
        bore(front,(x,y,.003),.00325,.014)
        mounts.append({'id':aid+f'.mount.{i+1}','kind':'accessory_pad_hole','position_local':[x,y,0],
                       'axis_local':[0,0,-1],'mate':'powerplant.accessory.oil_pump mounting pad'})
    # Nominal lip-seal cartridge, fitted in the adapter counterbore.
    seal=axial('_pump_drive_seal',.012,0,0,.0092,.0168,.00704,'black_enamel')
    part(seal,'drive_seal','Replaceable drive-shaft seal cartridge','black_enamel',
         requires=('drive_coupling',),axis=(0,0,-1),bevel=.0001,process='assembled radial seal')

    shaft=axial('_pump_drive_shaft',c['drive_radius'],0,0,c['drive_front_z'],c['drive_rear_z'])
    for sign in (-1,1):
        g.boolean(shaft,g.box('_pump_tang_flat',(.024,.010,c['tang_length']+.0002),
                             matrix=frame((0,sign*.008,c['drive_front_z']+c['tang_length']/2-.0001))))
    coupling=axial('_pump_double_tang',c['coupling_radius'],0,0,c['coupling_front_z'],c['coupling_rear_z'])
    for radius,z0,z1 in ((.01215,-.0472,-.0308),(.00715,c['drive_front_z']-.0002,c['coupling_rear_z']+.0002)):
        socket=axial('_pump_tang_socket',radius,0,0,z0,z1)
        g.boolean(socket,g.box('_pump_socket_flats',(.030,.0063,z1-z0+.002),
                              matrix=frame((0,0,(z0+z1)/2))),'INTERSECT')
        g.boolean(coupling,socket)
    part(coupling,'drive_coupling','Removable double-tang oil-pump coupling',axis=(0,0,-1),bevel=.0001,
         connectors=({'id':aid+'.input','kind':'blind_drive_tang_socket','position_local':[0,0,c['coupling_front_z']],
                      'axis_local':[0,0,-1],'mate':'powerplant.accessory.oil_pump.output'},))
    spindle=axial('_pump_idler_spindle',c['idler_radius'],.040,0,.027,c['drive_rear_z'])

    for s in c['stages']:
        name=s['id'];z0,z1=s['body_z'];g0,g1=s['gear_z'];mid=(g0+g1)/2
        body=casting('_pump_'+name+'_casting',z0,z1);chamber(body,z0,z1)
        for x,y in c['cover_bolts']:bore(body,(x,y,(z0+z1)/2),.0027,z1-z0+.004)
        gear_deps=('plate.separator',) if name=='pressure' else ('plate.rear',)
        for which,(x,y) in zip(('drive','idler'),c['gear_centres']):
            obj=gear('_pump_'+name+'_'+which,c['teeth'],c['module'],g1-g0,frame((x,y,mid)),
                     inner=.0071 if which=='drive' else .0091,
                     phase=0 if which=='drive' else math.pi/c['teeth'])
            if which=='drive':
                key_p=(.0068,0,mid)
                for target in (obj,shaft):g.boolean(target,g.box('_pump_keyway',(.0026,.0026,g1-g0-.0006),matrix=frame(key_p)))
                part(g.box('_pump_gear_key',(.0024,.0024,g1-g0-.0008),'polished_steel',frame(key_p)),
                     name+'.key',name.title()+' gear parallel key',requires=(name+'.gear.drive',),axis=(1,0,0),bevel=.00004)
            else:
                bush=axial('_pump_idler_bush',.009,x,y,g0+.0001,g1-.0001,.0061,'bronze')
                part(bush,name+'.idler_bush',name.title()+' idler gear bronze bush','bronze',
                     requires=(name+'.gear.idler',),bevel=.00005)
            part(obj,name+'.gear.'+which,name.title()+' '+which+' pumping gear',requires=gear_deps,bevel=.00005,process='hobbed and ground steel')
        # Radial inlet/outlet fittings have open axial bores and separate washers.
        for sign,role in ((-1,'inlet'),(1,'outlet')):
            radius=s['passage_radius'];pr=s['port_radius'];face=c['body_depth']/2
            bore(body,(.020,sign*.034,mid),radius,.070,(0,sign,0))
            bore(body,(.020,sign*(face-.003),mid),pr+.00015,.009,(0,sign,0))
            fit_frame=frame((.020,sign*(face+.0006),mid),(0,sign,0))
            profile=[(-.008,pr),(0,pr),(0,pr*1.34),(.006,pr*1.34),(.007,pr),(.021,pr),
                     (.023,radius+.001),(.023,radius),(-.008,radius)]
            fit=g.lathe('_pump_oil_union',profile,'bronze',fit_frame,64)
            hexagon=g.cylinder('_pump_union_hex',pr*1.5,.006,'bronze',fit_frame@Matrix.Translation((0,0,.003)),segments=6)
            g.boolean(fit,hexagon,'UNION')
            g.boolean(fit,g.cylinder('_pump_union_bore',radius,.036,matrix=fit_frame@Matrix.Translation((0,0,.008))))
            pid=name+'.port.'+role
            part(fit,pid,name.title()+' '+role+' open oil-line union','bronze',axis=(0,sign,0),bevel=.0001,
                 connectors=({'id':aid+'.'+pid+'.hose','kind':'oil_line_union','position_local':[.020,sign*(face+.0236),mid],
                              'axis_local':[0,sign,0],'mate':'External oil system installation pending'},))
            washer=g.cylinder('_oil_union_washer',pr*1.35,.0006,'copper',frame((.020,sign*(face+.0003),mid),(0,sign,0)),inner=pr+.0002)
            part(washer,pid+'.washer',name.title()+' '+role+' sealing washer','copper',requires=(pid,),axis=(0,sign,0),bevel=.00004)
        if name=='pressure':
            # A cored bypass wraps around the pumping cavities, not through them.
            vy=c['relief_y'];left=c['body_center_x']-c['body_width']/2
            bore(body,((left-.010+.0081)/2,vy,mid),c['relief_bore_radius'],.0081-left+.010,(1,0,0))
            bore(body,(.0165,vy,mid),.0035,.019,(1,0,0))
            route=[(-.027,vy,mid),(-.0305,.030,mid),(-.0305,-.030,mid),(.020,-.030,mid)]
            g.boolean(body,g.sweep('_pump_cored_bypass',route,.0035,matrix=root,sides=16))
            seat=g.cylinder('_oil_relief_seat',.0061,.003,'bronze',frame((.0065,vy,mid),(1,0,0)),inner=.0035)
            part(seat,'relief.seat','Replaceable relief-valve seat','bronze',requires=('relief.ball',),axis=(-1,0,0),bevel=.00004)
            bx=c['relief_seat_x']-math.sqrt(c['relief_ball_radius']**2-c['relief_seat_radius']**2)-.00005
            centre=(bx,vy,mid)
            part(ball('_relief_ball',centre,c['relief_ball_radius']),'relief.ball','Relief-valve steel ball',
                 requires=('relief.cup',),axis=(-1,0,0),bevel=0)
            cup=g.cylinder('_relief_spring_cup',.0056,.0048,'polished_steel',frame((-.0041,vy,mid),(1,0,0)))
            g.boolean(cup,ball('_relief_cup_spherical_seat',centre,c['relief_ball_radius']+.00005))
            part(cup,'relief.cup','Relief spring thrust cup',requires=('relief.spring',),axis=(-1,0,0),bevel=.00005)
            # Spring length describes its centreline: leave room for wire radius
            # at both end seats, rather than burying half a turn in each seat.
            spring_start=left+.0051;spring_end=-.0071
            spring=g.spring('_relief_spring',.0043,.00045,spring_end-spring_start,8,'polished_steel',frame((spring_start,vy,mid),(1,0,0)))
            part(spring,'relief.spring','Oil-pressure relief spring',requires=('relief.cap',),axis=(-1,0,0),bevel=0,process='wound spring steel')
            cap=g.cylinder('_relief_cap',.0095,.0064,'polished_steel',frame((left-.004,vy,mid),(1,0,0)),segments=6)
            g.boolean(cap,g.cylinder('_relief_cap_shank',.0061,.005,'polished_steel',frame((left+.0017,vy,mid),(1,0,0))),'UNION')
            part(cap,'relief.cap','Relief spring retaining plug',axis=(-1,0,0),bevel=.00012,process='machined threaded plug')
            washer=g.cylinder('_relief_cap_washer',.0094,.0008,'copper',frame((left-.0004,vy,mid),(1,0,0)),inner=.0062)
            part(washer,'relief.cap_washer','Relief-plug copper sealing washer','copper',requires=('relief.cap',),axis=(-1,0,0),bevel=.00004)
        body_deps=[name+'.gear.drive',name+'.gear.idler',name+'.port.inlet.washer',name+'.port.outlet.washer',*gear_deps]
        if name=='pressure':body_deps+=['relief.seat','relief.cap_washer']
        part(body,'body.'+name,name.title()+' gear chamber casting with oil passages','cast_alloy',requires=body_deps,
             bevel=.0003,process='cast, bored and ground')

    # Thin full-face gaskets remain outside the pumping chambers.
    for i,(z,dep) in enumerate(((.0400,'body.pressure'),(.0584,'plate.separator'),(.0648,'body.scavenge'),(.0952,'plate.rear'))):
        gasket=casting('_pump_split_gasket',z,z+c['gasket_thickness'],'gasket');chamber(gasket,z,z+c['gasket_thickness'])
        for x,y in c['cover_bolts']:bore(gasket,(x,y,z+.0002),.0028,.003)
        part(gasket,f'gasket.{i+1}',f'Pump split-face gasket {i+1}','gasket',requires=(dep,),bevel=.000025,process='die-cut gasket sheet')
    # Rear circlips and washers retain the two shafts. Their grooves are real.
    for name,obj,radius,x in (('drive',shaft,.007,0),('idler',spindle,.006,.040)):
        groove=axial('_shaft_clip_groove',radius+.001,x,0,.1095,.1105,radius-.00055)
        g.boolean(obj,groove)
        clip=g.lathe('_pump_shaft_circlip',[(.1096,radius+.002),(.1104,radius+.002),
                        (.1104,radius-.0005),(.1096,radius-.0005)],'polished_steel',frame((x,0,0)),64,
                        angle=math.radians(320),phase=math.radians(20))
        part(clip,name+'.clip',name.title()+' shaft external circlip',axis=(1,0,0),bevel=.000025)
        washer=axial('_shaft_thrust_washer',radius+.002,x,0,.10865,.10945,radius+.0001,'bronze')
        part(washer,name+'.washer',name.title()+' shaft thrust washer','bronze',requires=(name+'.clip',),bevel=.00003)
    part(shaft,'drive_shaft','Ground pump drive shaft with separate gear keys',
         requires=('pressure.gear.drive','scavenge.gear.drive','pressure.key','scavenge.key','drive.clip','drive.washer','drive_seal'),bevel=.00006)
    part(spindle,'idler_spindle','Stationary idler spindle',requires=('pressure.gear.idler','scavenge.gear.idler','idler.clip','idler.washer'),bevel=.00006)
    for i,(x,y) in enumerate(c['cover_bolts']):
        name=bolt_ids[i]
        bolt(name,(x,y,c['rear_z'][1]+.0007))
        g.fastener(aid+f'.cover_washer.{i+1:02d}',aid,frame((x,y,c['rear_z'][1]+.00035)),radius=.0025,
                   kind='washer',requires=(aid+'.'+name,))
    part(front,'plate.front','Integral mounting flange and drive-end bearing plate','cast_alloy',
         requires=('body.pressure',),axis=(0,0,-1),bevel=.0003,process='cast, bored and ground',connectors=mounts)
    part(separator,'plate.separator','Ground interstage bearing and separator plate','machined_alloy',
         requires=('body.scavenge','scavenge.gear.drive','scavenge.gear.idler'),bevel=.00015)
    part(rear,'plate.rear','Removable rear bearing cover','cast_alloy',
         requires=(*bolt_ids,'drive.clip','drive.washer','idler.clip','idler.washer'),bevel=.0003,process='cast, bored and ground')
    return {'assembly':aid,'design':c['design'],'known_incomplete':c['known_incomplete'],
            'part_count':len([p for p in g.PARTS if p.startswith(aid+'.')])}
