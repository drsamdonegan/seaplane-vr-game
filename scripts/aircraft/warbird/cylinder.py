"""One complete radial cylinder, authored at its assembled mechanical datum."""
import math
import json
import bpy
from mathutils import Matrix, Vector
from . import geometry as g


def build(config, number=1, piston_pin_radius=None):
    c=config['cylinder']; a=(number-1)*math.tau/config['cylinders']
    radial=Vector((0,math.sin(a),math.cos(a)))
    root=g.frame(radial*config['cylinder_base_radius'],radial,(1,0,0))
    aid=f"powerplant.cylinder.{number:02d}"
    g.assembly(aid,f"Cylinder {number:02d}",'powerplant',root)
    def put(obj,suffix,label,mat,requires=(),remove=None,process='machined'):
        return g.register(obj,aid+'.'+suffix,aid,label,mat,remove,requires,process)
    def local(v,axis=(0,0,1)):
        return root@g.frame(v,axis)

    # Continuous solid cross-section: fins belong to the barrel, not floating washers.
    wall=c['barrel_wall_radius']; ri=c['barrel_inner_radius']
    p=[(c['barrel_spigot_bottom'],wall),(0,wall),(0,c['flange_radius']),
       (c['flange_top'],c['flange_radius']),(c['flange_top'],wall)]
    for i in range(c['fin_count']):
        z=c['fin_first']+i*c['fin_pitch']
        r=c['fin_radius_base']+(c['fin_radius_top']-c['fin_radius_base'])*i/(c['fin_count']-1)
        p.extend([(z,wall),(z,r),(z+c['fin_thickness'],r),(z+c['fin_thickness'],wall)])
    p.extend([(c['barrel_top'],wall),(c['barrel_top'],ri),(c['barrel_spigot_bottom'],ri)])
    barrel=g.lathe(aid+'.barrel',p,'barrel_steel',root,config['segments'])
    flange_nuts=[]
    for i in range(c['flange_bolts']):
        ang=math.tau*(i+.5)/c['flange_bolts'];r=c['flange_bolt_circle']
        x,y=r*math.cos(ang),r*math.sin(ang)
        g.drill(barrel,(x,y,0.008),(0,0,1),c['flange_bolt_radius']*1.08,0.035,root)
        stud=g.cylinder('_stud',c['flange_bolt_radius'],0.045,'polished_steel',local((x,y,0.001)))
        put(stud,f"base_stud.{i+1:02d}",'Cylinder base stud','polished_steel',remove=(0,0,1),process='rolled thread')
        washer=aid+f'.base_washer.{i+1:02d}'
        nut=aid+f'.base_nut.{i+1:02d}';flange_nuts.append(nut)
        g.fastener(washer,aid,local((x,y,0.0166)),kind='washer',radius=c['flange_bolt_radius'],requires=(nut,))
        g.fastener(nut,aid,local((x,y,0.0203)),kind='nut',radius=c['flange_bolt_radius'])
    put(barrel,'barrel','Finned steel cylinder barrel','barrel_steel',flange_nuts+[aid+'.head'])
    g.finish(barrel,0.00015)
    gasket=g.cylinder('_base_gasket',c['flange_radius'],0.0006,'gasket',local((0,0,-0.0003)),inner=wall+.0004)
    for i in range(c['flange_bolts']):
        ang=math.tau*(i+.5)/c['flange_bolts'];r=c['flange_bolt_circle']
        g.drill(gasket,(r*math.cos(ang),r*math.sin(ang),0),(0,0,1),c['flange_bolt_radius']*1.08,.008,root)
    put(gasket,'base_gasket','Cylinder base gasket','gasket',(aid+'.barrel',))

    # Cast head, hollow combustion chamber and cast fins. Actual seat/guide bores.
    p=[(c['head_bottom'],0.084)]
    for i in range(c['head_fin_count']):
        z=c['head_bottom']+0.004+i*c['head_fin_pitch']
        r=c['head_fin_radius']-(0.010 if i==c['head_fin_count']-1 else 0)
        p.extend([(z,0.091),(z,r),(z+c['head_fin_thickness'],r),(z+c['head_fin_thickness'],0.091)])
    p.extend([(c['head_top'],0.083),(c['head_top'],0),
              (c['head_bottom']+c['chamber_depth']+0.014,0),
              (c['head_bottom']+c['chamber_depth']+0.007,0.043),
              (c['head_bottom']+0.019,c['chamber_radius']),
              (c['head_bottom'],c['chamber_radius'])])
    head=g.lathe('_head',p,'cast_alloy',root,config['segments'])
    head_drills=[]
    def cut_head(position,axis,radius,length):
        head_drills.append((position,axis,radius,length))
    head_removal=[]
    for vi,side in enumerate((-1,1)):
        tag='intake' if vi==0 else 'exhaust'
        tilt=math.radians(c['valve_tilt_degrees'])
        va=Vector((0,side*math.sin(tilt),math.cos(tilt)))
        seat=Vector((0,side*c['valve_y'],c['valve_seat_z']))
        vm=root@g.frame(seat,va)
        valve_r=c['valve_head_radii'][vi]
        # The ports meet the back of each valve seat rather than terminate on a surface.
        cut_head(seat,va,valve_r*0.88,0.045)
        cut_head(seat+va*0.038,va,0.0082,0.083)
        cut_head(seat+va*0.0405,va,0.018,0.023)
        port_z=c['valve_seat_z']+0.013
        cut_head((-0.061,side*0.047,port_z),(1,0,0),0.018,0.14)
        seat_obj=g.cylinder('_valve_seat',valve_r+0.0025,0.005,'bronze',vm,inner=valve_r*.87)
        put(seat_obj,tag+'.seat',tag.title()+' valve seat','bronze',(aid+'.'+tag+'.valve',),process='pressed seat')
        guide=g.cylinder('_guide',0.008,0.040,'bronze',g.translated(vm,(0,0,0.036)),inner=c['valve_stem_radius']+.00015)
        put(guide,tag+'.guide',tag.title()+' valve guide','bronze',(aid+'.'+tag+'.valve',),process='pressed bushing')
        spring_seat=g.cylinder('_spring_seat',.0168,.0015,'polished_steel',g.translated(vm,(0,0,.031)),inner=.0082)
        put(spring_seat,tag+'.spring_seat',tag.title()+' spring seat washer','polished_steel',
            (aid+'.'+tag+'.spring.1',aid+'.'+tag+'.spring.2'))
        valve=g.lathe('_valve',[(0,valve_r*.88),(.002,valve_r),(.005,valve_r),
                              (.013,.009),(.022,c['valve_stem_radius']),
                              (c['valve_stem_length'],c['valve_stem_radius']),
                              (c['valve_stem_length'],0),(0,0)],'polished_steel',vm,64)
        put(valve,tag+'.valve',tag.title()+' poppet valve','polished_steel',
            (aid+'.'+tag+'.keeper_a',aid+'.'+tag+'.keeper_b',aid+'.head'),remove=tuple(-va),process='forged and ground')
        g.finish(valve,0.00015)
        for si,(sr,wr,turns) in enumerate(((c['spring_radius'],c['spring_wire_radius'],c['spring_turns']),
                                        (0.0093,0.0013,8))):
            spring=g.spring('_spring',sr,wr,c['spring_length'],turns,'barrel_steel',g.translated(vm,(0,0,.032)),phase=si)
            put(spring,tag+f'.spring.{si+1}',tag.title()+' '+('outer' if si==0 else 'inner')+' valve spring',
                'barrel_steel',(aid+'.'+tag+'.spring_retainer',),process='wound spring steel')
            g.finish(spring,0)
        retainer=g.lathe('_retainer',[(.069,.008),(.069,.017),(.073,.017),(.075,.008),(.075,.0047),(.069,.0047)],
                         'polished_steel',vm,64)
        put(retainer,tag+'.spring_retainer',tag.title()+' spring retainer','polished_steel',
            (aid+'.'+tag+'.keeper_a',aid+'.'+tag+'.keeper_b'))
        for ki in range(2):
            keeper=g.lathe('_keeper',[(.072,.006),(.077,.0058),(.077,.0042),(.072,.0042)],
                           'polished_steel',vm,24,angle=math.pi-.04,phase=ki*math.pi+.02)
            put(keeper,tag+'.keeper_'+('a' if ki==0 else 'b'),'Split valve keeper','polished_steel',
                (aid+'.'+tag+'.rocker',))

        # Rocker pedestal is cast with the head; bushing, shaft and arm remain removable.
        pivot=Vector((c['rocker_axis_x'],side*.058,c['rocker_pivot_z']))
        for ear_side in (-1,1):
            pedestal=g.box('_pedestal',(.030,.009,.069),'cast_alloy',local(pivot+Vector((0,ear_side*.0135,-.0265))))
            g.boolean(head,pedestal,'UNION')
            ear_bush=g.cylinder('_shaft_support_bush',.0074,.009,'bronze',local(pivot+Vector((0,ear_side*.0135,0)),(0,1,0)),inner=.0051)
            put(ear_bush,tag+('.support_bush.left' if ear_side<0 else '.support_bush.right'),tag.title()+' rocker support bushing','bronze',(aid+'.'+tag+'.shaft',),remove=(0,ear_side,0),process='pressed bronze')
        bush=g.cylinder('_rocker_bush',.0074,.025,'bronze',local(pivot,(0,1,0)),inner=.0051)
        put(bush,tag+'.rocker_bush',tag.title()+' rocker shaft bushing','bronze',(aid+'.'+tag+'.shaft',))
        shaft=g.cylinder('_rocker_shaft',.005,.039,'polished_steel',local(pivot,(0,1,0)))
        put(shaft,tag+'.shaft',tag.title()+' rocker shaft','polished_steel',(aid+'.'+tag+'.cover',),remove=(0,1,0))
        profile=[(-.046,-.012),(-.034,-.004),(-.012,.009),(.014,.009),(.050,.006),
                 (.050,-.005),(.011,-.005),(-.012,-.005),(-.035,-.018),(-.046,-.019)]
        verts=[(x,y,z) for y in (-.006,.006) for x,z in profile];n=len(profile)
        faces=[tuple(reversed(range(n))),tuple(range(n,n*2))]
        faces += [(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)]
        rocker=g.raw_mesh('_rocker',verts,faces,'forged_steel',local(pivot))
        boss=g.cylinder('_rocker_boss',.012,.013,matrix=local(pivot,(0,1,0)))
        g.boolean(rocker,boss,'UNION');g.drill(rocker,pivot,(0,1,0),.0076,.04,root)
        put(rocker,tag+'.rocker',tag.title()+' forged rocker arm','forged_steel',
            (aid+'.'+tag+'.shaft',aid+'.'+tag+'.adjuster'),remove=(0,1,0),process='forged')
        g.finish(rocker,.0015)
        roller_pos=pivot+Vector((-.040,0,-.011))
        roller=g.cylinder('_roller',.006,.009,'polished_steel',local(roller_pos,(0,1,0)),inner=.002)
        put(roller,tag+'.roller',tag.title()+' rocker contact roller','polished_steel',(aid+'.'+tag+'.roller_pin',))
        roller_pin=g.cylinder('_roller_pin',.002,.015,'polished_steel',local(roller_pos,(0,1,0)))
        put(roller_pin,tag+'.roller_pin',tag.title()+' contact roller pin','polished_steel',(aid+'.'+tag+'.cover',),remove=(0,1,0))
        adjust=g.cylinder('_adjuster',.0034,.023,'polished_steel',local(pivot+Vector((.046,0,0))))
        put(adjust,tag+'.adjuster',tag.title()+' tappet clearance adjuster','polished_steel',(aid+'.'+tag+'.cover',))
        g.fastener(aid+'.'+tag+'.adjuster_locknut',aid,local(pivot+Vector((.046,0,.014))),radius=.0034,kind='nut')
        rod_top=pivot+Vector((.046,0,-.010))
        rod_bottom=Vector((.130,side*.036,-.059))
        rod_axis=rod_top-rod_bottom
        cut_head(rod_top-rod_axis.normalized()*.050,rod_axis,.0093,.140)
        rod_frame=root@g.frame((rod_top+rod_bottom)*.5,rod_axis)
        pushrod=g.cylinder('_pushrod',.0038,rod_axis.length,'polished_steel',rod_frame)
        put(pushrod,tag+'.pushrod',tag.title()+' pushrod','polished_steel',(aid+'.'+tag+'.rocker',aid+'.'+tag+'.pushrod_tube'))
        tube=g.cylinder('_pushrod_tube',.009,rod_axis.length-.032,'polished_steel',rod_frame,inner=.0074)
        put(tube,tag+'.pushrod_tube',tag.title()+' pushrod oil-return tube','polished_steel',
            (aid+'.'+tag+'.tube_seal_top',aid+'.'+tag+'.tube_seal_bottom'))
        g.finish(tube,.0003)
        for end,sign in [('top',1),('bottom',-1)]:
            seal=g.cylinder('_tube_seal',.0115,.012,'black_enamel',g.translated(rod_frame,(0,0,sign*(rod_axis.length-.040)/2)),inner=.0091)
            put(seal,tag+'.tube_seal_'+end,tag.title()+' pushrod tube '+end+' seal','black_enamel',(aid+'.'+tag+'.rocker',))

        # Separate open-backed rocker covers and thin fitted gaskets.
        cc=Vector((c['cover_center_x'],side*c['cover_center_y'],(c['cover_top']+c['cover_bottom'])/2))
        size=(c['cover_width'],c['cover_depth'],c['cover_top']-c['cover_bottom'])
        # Cast rocker box encloses the springs; its upper machined lip receives the cover.
        rocker_box=g.rounded_plate('_cast_rocker_box',size[0],size[1],.050,.008,
                                   matrix=local((cc.x,cc.y,.315)),wall=.003)
        g.boolean(head,rocker_box,'UNION')
        cover=g.box('_cover',size,'black_enamel',local(cc))
        g.apply_bevel(cover,.008,5)
        cavity=g.box('_cover_cavity',(size[0]-.004,size[1]-.004,size[2]),matrix=local(cc+Vector((0,0,-.004))))
        g.apply_bevel(cavity,.006,5)
        g.boolean(cover,cavity)
        cover_bolts=[]
        for bi,by in enumerate((-.020,.020)):
            bp=cc+Vector((0,by,size[2]/2))
            post=g.cylinder('_cover_mount_post',.0065,.091,matrix=local((bp.x,bp.y,.3435)))
            g.boolean(head,post,'UNION')
            cut_head((bp.x,bp.y,.382),(0,0,1),.0026,.034)
            g.drill(cover,bp,(0,0,1),.0032,.012,root)
            pid=aid+'.'+tag+f'.cover_screw.{bi+1}';cover_bolts.append(pid)
            g.fastener(pid,aid,local(bp),radius=.003,length=.025)
        cut_head(pivot,(0,1,0),.0075,.06)
        put(cover,tag+'.cover',tag.title()+' rocker cover','black_enamel',cover_bolts,process='pressed alloy and enamel')
        g.finish(cover,.0025)
        head_removal.extend([aid+'.'+tag+'.pushrod',aid+'.'+tag+'.cover'])
        gasket=g.rounded_plate('_rocker_gasket',size[0],size[1],.0012,.008,'gasket',
                               local((cc.x,cc.y,c['cover_bottom'])),wall=.003)
        put(gasket,tag+'.cover_gasket',tag.title()+' rocker cover gasket','gasket',(aid+'.'+tag+'.cover',))

    # Two separately removable plugs, with a port into the combustion chamber.
    for pi,side in enumerate((-1,1)):
        pm=local((side*.073,0,.251),(side,0,.35))
        cut_head((side*.073,0,.251),(side,0,.35),.0075,.050)
        plug=g.lathe('_spark_plug',[(-.016,.0068),(0,.0068),(0,.010),(.008,.010),
                                    (.008,.0055),(.030,.0055),(.035,.0035),(.038,.0035),(.038,0),(-.016,0)],
                     'ceramic',pm,48)
        # A spark plug is replaced as an assembled service item; ceramic/metal material slots are distinct.
        plug.data.materials.append(g.MATERIALS['polished_steel'])
        for poly in plug.data.polygons:
            if poly.center.z < .009 or poly.center.z > .031:poly.material_index=1
        put(plug,f'spark_plug.{pi+1}','Shielded spark plug '+str(pi+1),'ceramic',process='assembled spark plug')
        head_removal.append(aid+f'.spark_plug.{pi+1}')
        g.finish(plug,.00025)
    for position,axis,radius,length in head_drills:
        g.drill(head,position,axis,radius,length,root)
    put(head,'head','Finned cast cylinder head with rocker pedestals','cast_alloy',head_removal,process='cast, bored and threaded')
    g.finish(head,.00022)

    # Hollow piston, pin bosses, pin and individual gapped rings.
    theta=math.radians(config['crank_angle_degrees'])
    throw=config['stroke']/2
    pin_r=piston_pin_radius or (throw*math.cos(theta-a)+math.sqrt(config['master_rod_length']**2-(throw*math.sin(theta-a))**2))
    pin_z=pin_r-config['cylinder_base_radius']; crown=pin_z+c['piston_crown_above_pin']
    skirt=pin_z-c['piston_skirt_below_pin'];pr=c['piston_radius']
    # Body goes upward; four machined annular grooves receive the separate rings.
    p=[(skirt,pr)]
    for offset in reversed(c['ring_offsets_below_crown']):
        z=crown-offset;h=c['ring_height']
        p.extend([(z-h*.6,pr),(z-h*.6,pr-c['ring_depth']),(z+h*.6,pr-c['ring_depth']),(z+h*.6,pr)])
    p.extend([(crown,pr),(crown,0),(crown-.006,0),(crown-.006,pr-c['piston_wall']),
              (skirt,pr-c['piston_wall'])])
    piston=g.lathe('_piston',p,'machined_alloy',root,config['segments'])
    for side in (-1,1):
        boss=g.cylinder('_pin_boss',.021,.022,matrix=local((side*.052,0,pin_z),(1,0,0)))
        g.boolean(piston,boss,'UNION')
    g.drill(piston,(0,0,pin_z),(1,0,0),c['piston_pin_radius']+.00015,.18,root)
    # Drain holes behind the oil ring are machined through the skirt wall.
    oz=crown-c['ring_offsets_below_crown'][-1]
    for i in range(12):
        t=math.tau*i/12;ax=Vector((math.cos(t),math.sin(t),0))
        g.drill(piston,ax*(pr-.002)+Vector((0,0,oz)),ax,.0014,.013,root)
    put(piston,'piston','Forged hollow piston with ring grooves and pin bosses','machined_alloy',
        (aid+'.barrel',aid+'.piston_pin'),process='forged and machined')
    g.finish(piston,.0002)
    for i,off in enumerate(c['ring_offsets_below_crown']):
        z=crown-off;h=c['ring_height']/2
        ring=g.lathe('_ring',[(z-h,ri-.00008),(z+h,ri-.00008),
                             (z+h,pr-c['ring_depth']+.0002),(z-h,pr-c['ring_depth']+.0002)],
                     'barrel_steel',root,96,angle=math.tau-c['ring_gap_radians'],phase=i*1.7)
        put(ring,f'piston_ring.{i+1}',('Compression' if i<3 else 'Oil-control')+' ring '+str(i+1),
            'barrel_steel',(aid+'.barrel',),process='split ground ring')
        g.finish(ring,.00008)
    pin=g.cylinder('_piston_pin',c['piston_pin_radius'],c['piston_pin_length'],'polished_steel',
                   local((0,0,pin_z),(1,0,0)),inner=c['piston_pin_bore'])
    put(pin,'piston_pin','Hollow floating piston pin','polished_steel',
        (aid+'.pin_plug.front',aid+'.pin_plug.rear',aid+'.barrel'),remove=(1,0,0),process='ground hollow forging')
    for side,tag in ((-1,'rear'),(1,'front')):
        plug=g.lathe('_pin_plug',[(-.004,.0078),(0,.0078),(0,.014),(.003,.014),(.005,.012),(.005,0),(-.004,0)],
                     'machined_alloy',local((side*c['piston_pin_length']/2,0,pin_z),(side,0,0)),48)
        put(plug,'pin_plug.'+tag,'Piston pin '+tag+' aluminium end plug','machined_alloy',(aid+'.barrel',),remove=(side,0,0))
    return {'assembly':aid,'radial':list(radial),'pin_radius_m':pin_r,'parts':len([k for k in g.PARTS if k.startswith(aid+'.')])}


def instantiate(config,number,piston_pin_radius,template_pin_radius):
    """Separate objects for identical manufactured pieces, sharing immutable geometry.

    Pistons/pins/rings translate as a group to the solved linkage position. Every
    instance retains independent part identity, transforms and service relations.
    """
    template='powerplant.cylinder.01';aid=f'powerplant.cylinder.{number:02d}'
    a=(number-1)*math.tau/config['cylinders'];radial=Vector((0,math.sin(a),math.cos(a)))
    root=g.frame(radial*config['cylinder_base_radius'],radial,(1,0,0))
    g.assembly(aid,f'Cylinder {number:02d}','powerplant',root)
    basis=root@g.ASSEMBLIES[template].matrix_world.inverted()
    originals=[(pid,obj) for pid,obj in g.PARTS.items() if pid.startswith(template+'.')]
    for old_id,source in originals:
        pid=old_id.replace(template,aid);obj=source.copy();obj.parent=None
        g.collection('Service parts').objects.link(obj)
        world=basis@source.matrix_world
        if '.piston' in old_id or '.pin_plug.' in old_id:
            world.translation+=radial*(piston_pin_radius-template_pin_radius)
        obj.matrix_world=world
        dependencies=[x.replace(template,aid) for x in json.loads(source['remove_after'])]
        g.register(obj,pid,aid,source['label'],source['material_role'],
                   remove=list(source['removal_vector_in_assembly']),requires=dependencies,
                   process=source['manufacturing_process'],role=source['service_role'])
        obj['shared_geometry_template_id']=old_id
    return {'assembly':aid,'radial':list(radial),'pin_radius_m':piston_pin_radius,
            'parts':len(originals),'shared_geometry_template':template}
