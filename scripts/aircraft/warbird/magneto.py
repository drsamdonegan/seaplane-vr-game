"""Original nine-terminal magneto, with inspectable electromechanical internals.

Local Z runs from the engine mounting face towards the rear distributor cap.
The geometry is a construction candidate until generated and reviewed through MCP.
"""
import json
import math
from pathlib import Path
from mathutils import Matrix, Vector
from . import geometry as g
from .timing import gear


def load_config():
    return json.loads(Path(__file__).with_name('magneto.json').read_text(encoding='utf-8'))


def build(side='left', matrix=None, mount_dependencies=()):
    c=load_config();root=matrix or Matrix.Identity(4)
    aid='powerplant.ignition.magneto.'+side
    g.assembly(aid,side.title()+' nine-terminal magneto','powerplant',root)
    d=c['distributor_center_y'];zgear=c['gear_plane_z'];rotor_angle=math.radians(c['rotor_angle_degrees'])
    def frame(p,axis=(0,0,1),tangent=None):return root@g.frame(p,axis,tangent)
    def part(obj,suffix,label,mat='polished_steel',requires=(),remove=None,bevel=.0002,process='machined'):
        g.register(obj,aid+'.'+suffix,aid,label,mat,remove=remove,
                   requires=[aid+'.'+name for name in requires],process=process)
        if bevel:g.finish(obj,bevel)
        return obj
    def bolt(suffix,p,radius=.0015,length=.012,requires=(),axis=(0,0,1)):
        return g.fastener(aid+'.'+suffix,aid,frame(p,axis),radius=radius,length=length,
                          requires=[aid+'.'+name for name in requires])
    def bore(obj,p,radius,length,axis=(0,0,1)):return g.drill(obj,p,axis,radius,length,root)

    # The mounting flange has real curved timing-adjustment slots.
    body=g.lathe('_magneto_body',[(0,c['flange_radius']),(.006,c['flange_radius']),
        (.011,c['body_radius']),(.101,c['body_radius']),(.103,.063),(.103,c['body_inner_radius']),
        (.009,c['body_inner_radius']),(.009,.015),(0,.015)],'black_enamel',root,96)
    mount_ids=[]
    for i,a in enumerate((0,math.pi)):
        cut=g.lathe('_timing_adjustment_slot',[(-.006,.0744),(.014,.0744),(.014,.0676),(-.006,.0676)],
                    matrix=root,segments=16,angle=math.radians(20),phase=a-math.radians(10))
        g.boolean(body,cut)
        p=Vector((c['mount_bolt_circle']*math.cos(a),c['mount_bolt_circle']*math.sin(a),.00642))
        suffix=f'mount_bolt.{i+1}';mount_ids.append(suffix)
        g.fastener(aid+f'.mount_washer.{i+1}',aid,frame(p),radius=.003,kind='washer',requires=(aid+'.'+suffix,))
        b=bolt(suffix,(p.x,p.y,.00684),radius=.003,length=.022)
        b['remove_after']=json.dumps(list(mount_dependencies))

    # A full rear bearing plate supports both shafts; it is not a decorative lid.
    plate=g.cylinder('_bearing_plate',.065,.008,'cast_alloy',frame((0,0,.107)))
    g.boolean(plate,g.cylinder('_distributor_plate_lobe',.055,.008,matrix=frame((0,d,.107))),'UNION')
    bore(plate,(0,0,.107),.015,.020);bore(plate,(0,d,.107),.010,.020)
    plate_bolts=[]
    for i in range(6):
        a=math.tau*(i+.5)/6;p=Vector((.0625*math.cos(a),.0625*math.sin(a),.111))
        suffix=f'bearing_plate_bolt.{i+1}';plate_bolts.append(suffix)
        bore(plate,p,.0017,.020);bore(body,(p.x,p.y,.098),.00135,.014)
        bolt(suffix,p,requires=('gear_cover',))
    # Insulated passages carry primary and secondary leads through the bearing plate.
    for x,r in ((-.024,.0035),(.024,.0025)):bore(plate,(x,-.041,.107),r,.020)
    part(plate,'bearing_plate','Rear rotor and distributor bearing plate','cast_alloy',
         requires=plate_bolts+['pinion','distributor_gear'],process='cast and bored')
    part(body,'housing','Flanged magneto housing with timing slots','black_enamel',
         requires=mount_ids+['bearing_plate','rotor','coil.core'],bevel=.0006,process='cast and machined')

    for tag,z in [('front',.009),('rear',.107)]:
        bearing=g.cylinder('_rotor_bearing',.0149,.008,'polished_steel',frame((0,0,z)),inner=.0071)
        part(bearing,'bearing.'+tag,'Rotor '+tag+' bearing cartridge',requires=('shaft',),bevel=.00012)
    part(g.cylinder('_drive_seal',.0149,.003,'electrical_insulation',frame((0,0,.001)),inner=.0069),
         'drive_seal','Drive-shaft oil seal','electrical_insulation',requires=('shaft',),bevel=.0001,process='moulded seal')
    impulse=side=='left' and c.get('impulse_coupling_left',False)
    shaft=g.cylinder('_magneto_shaft',c['shaft_radius'],.203 if impulse else .183,'polished_steel',frame((0,0,.0465 if impulse else .0565)))
    # Drive tang at the mounting end and a keyed pinion seat are actual machined features.
    for sign in (-1,1):
        g.boolean(shaft,g.box('_drive_tang_flat',(.02,.008,.026),matrix=frame((0,sign*.008,-.030))))
    key_frame=frame((.0068,0,zgear))
    g.boolean(shaft,g.box('_pinion_keyway',(.003,.0022,.012),matrix=key_frame))
    part(shaft,'shaft','Ground magneto input shaft and drive tang',requires=('pinion','breaker.cam','bearing_plate'),bevel=.00012)
    key=g.box('_shaft_key',(.0029,.002,.008),'polished_steel',key_frame)
    part(key,'pinion_key','Timing pinion key',requires=('pinion',),remove=(1,0,0),bevel=.00008)

    rotor=g.box('_permanent_magnet_core',(.042,.020,c['rotor_length']),'magnet_steel',frame((0,0,c['rotor_center_z'])))
    for a in (0,math.pi):
        pole=g.lathe('_rotating_pole',[(-.026,c['rotor_radius']),(.026,c['rotor_radius']),(.026,.015),(-.026,.015)],
                     matrix=frame((0,0,c['rotor_center_z'])),segments=40,angle=math.radians(110),phase=a-math.radians(55))
        g.boolean(rotor,pole,'UNION')
    bore(rotor,(0,0,c['rotor_center_z']),.00715,.070)
    rotor.matrix_world=root@Matrix.Rotation(rotor_angle,4,'Z')@root.inverted()@rotor.matrix_world
    part(rotor,'rotor','Two-pole permanent-magnet rotor','magnet_steel',requires=('shaft',),process='magnet and pole assembly')
    rotor['speed_ratio_to_crank']=c['rotor_speed_to_crank']

    # Laminated flux path and concentric primary/secondary winding packs are separate
    # components. Fine secondary turns remain a packed winding, not fake thick cable.
    core=g.box('_coil_core_crossbar',(.078,.009,.025),'magnet_steel',frame((0,-.043,.055)))
    for sign in (-1,1):
        g.boolean(core,g.box('_coil_core_leg',(.009,.056,.025),matrix=frame((sign*.0345,-.019,.055))),'UNION')
        shoe=g.lathe('_fixed_pole_shoe',[(-.0125,.0355),(.0125,.0355),(.0125,.0273),(-.0125,.0273)],
                     matrix=frame((0,0,.055)),segments=40,angle=math.radians(100),phase=(0 if sign>0 else math.pi)-math.radians(50))
        g.boolean(core,shoe,'UNION')
    core_bolts=[]
    for i,sign in enumerate((-1,1)):
        p=(sign*.0345,-.017,.0675);suffix=f'coil.core_bolt.{i+1}';core_bolts.append(suffix)
        # Integral front casting pillars, receiving holes and separate retaining bolts.
        pillar=g.cylinder('_core_mount_pillar',.0055,.0345,matrix=frame((p[0],p[1],.02525)))
        # Housing already registered: remove finishing modifiers before machining it.
        for mod in list(body.modifiers):body.modifiers.remove(mod)
        g.boolean(body,pillar,'UNION');bore(body,(p[0],p[1],.038),.00135,.018)
        bore(core,(p[0],p[1],.055),.0017,.060)
        bolt(suffix,p,length=.034,requires=('bearing_plate',))
    g.finish(body,.0006)
    part(core,'coil.core','Laminated core and fixed pole shoes','magnet_steel',requires=core_bolts+['rotor'],bevel=.00018,process='lamination stack')
    coil_frame=frame((0,-.043,.055),(1,0,0),(0,0,1))
    for tag,w,h,wall,mat,label in [
        ('bobbin',.028,.012,.001,'bakelite','Insulating coil bobbin'),
        ('primary',.031,.015,.0014,'copper','Primary copper winding pack'),
        ('secondary',.037,.021,.0028,'coil_varnish','Fine secondary winding pack'),
        ('wrap',.039,.023,.0008,'electrical_insulation','Coil insulating wrap')]:
        obj=g.rounded_plate('_coil_'+tag,w,h,.038,.0025,mat,coil_frame,wall=wall)
        req=('coil.core',) if tag=='bobbin' else ('coil.'+{'primary':'secondary','secondary':'wrap','wrap':'core'}[tag],)
        part(obj,'coil.'+tag,label,mat,requires=req,remove=(1,0,0),bevel=.0001,process='wound and insulated')

    pinion=gear('_magneto_pinion',c['pinion_teeth'],c['gear_module'],c['gear_width'],frame((0,0,zgear)),
                inner=.00715,phase=math.pi/2+rotor_angle)
    g.boolean(pinion,g.box('_pinion_key_slot',(.003,.0022,.012),matrix=key_frame))
    part(pinion,'pinion','18-tooth distributor drive pinion',requires=('pinion_retainer',),bevel=.00008,process='hobbed steel')
    part(g.cylinder('_pinion_retainer',.009,.0015,'polished_steel',frame((0,0,.1252)),inner=.00705),
         'pinion_retainer','Pinion retaining ring',requires=('gear_cover',),bevel=.00006,process='spring steel')
    distributor=gear('_distributor_gear',c['distributor_teeth'],c['gear_module'],c['gear_width'],frame((0,d,zgear)),
                     inner=.0041,phase=-math.pi/2+math.pi/c['distributor_teeth']-rotor_angle*c['pinion_teeth']/c['distributor_teeth'])
    part(distributor,'distributor_gear','81-tooth distributor reduction gear',requires=('distributor.gear_nut',),bevel=.00008,process='hobbed steel')
    distributor['speed_ratio_to_rotor']=-c['pinion_teeth']/c['distributor_teeth']
    part(g.cylinder('_distributor_shaft',.004,.052,'polished_steel',frame((0,d,.124))),
         'distributor.shaft','Distributor spindle',requires=('distributor.rotor','distributor_gear'),bevel=.00008)
    part(g.cylinder('_distributor_bearing',.0099,.006,'bronze',frame((0,d,.107)),inner=.0041),
         'distributor.bearing','Distributor spindle bearing','bronze',requires=('distributor.shaft',),bevel=.00008)
    g.fastener(aid+'.distributor.gear_nut',aid,frame((0,d,.1265)),radius=.004,kind='nut',requires=(aid+'.gear_cover',))

    # Pear-shaped cover contains the gear train and breaker compartment.
    cover=g.cylinder('_gear_cover',.065,.034,'black_enamel',frame((0,0,.128)))
    g.boolean(cover,g.cylinder('_gear_cover_lobe',.056,.034,matrix=frame((0,d,.128))),'UNION')
    for y,r in ((0,.060),(d,.051)):
        bore(cover,(0,y,.125),r,.034)
    bore(cover,(0,d,.145),.048,.022)
    g.boolean(cover,g.rounded_plate('_breaker_access',.060,.050,.020,.006,matrix=frame((0,-.023,.145))))
    cover_bolts=[]
    for mod in list(plate.modifiers):plate.modifiers.remove(mod)
    for i,(x,y) in enumerate(((-.061,0),(.061,0),(-.035,d+.041),(.035,d+.041))):
        suffix=f'gear_cover_bolt.{i+1}';cover_bolts.append(suffix)
        bore(cover,(x,y,.131),.0017,.040);bore(plate,(x,y,.107),.00135,.016)
        bolt(suffix,(x,y,.145),length=.040,requires=('distributor.cap',))
    part(cover,'gear_cover','Removable gear and breaker housing','black_enamel',requires=cover_bolts,bevel=.0005,process='cast and machined')
    # Refinish plate after its cover bolt holes are machined.
    g.finish(plate,.0002)

    breaker=g.rounded_plate('_breaker_plate',.056,.058,.002,.005,'polished_steel',frame((0,-.023,.130)))
    for i,x in enumerate((-.022,.022)):
        bore(breaker,(x,-.028,.130),.0014,.008)
        bolt(f'breaker.plate_screw.{i+1}',(x,-.028,.131),radius=.0012,length=.006,requires=('breaker.cover',))
    part(breaker,'breaker.plate','Breaker-point mounting plate',requires=('breaker.plate_screw.1','breaker.plate_screw.2'),bevel=.0001)
    cam=g.lathe('_breaker_cam',[(-.003,.008),(.003,.008),(.003,.0071),(-.003,.0071)],
                'polished_steel',frame((0,0,.135)),64)
    # Two raised cam noses correspond to the two-pole magnet's two field reversals.
    for sign in (-1,1):
        g.boolean(cam,g.cylinder('_breaker_lobe',.0025,.006,matrix=frame((sign*.0069,0,.135))),'UNION')
    bore(cam,(0,0,.135),.0071,.012)
    part(cam,'breaker.cam','Two-lobe contact-breaker cam',requires=('gear_cover',),bevel=.0001)
    pivot=(-.020,-.017,.1323)
    pivot_pin=g.cylinder('_breaker_pivot',.0015,.0096,'polished_steel',frame(pivot))
    bore(pivot_pin,(-.020,-.017,.134),.001,.010)
    part(pivot_pin,
         'breaker.pivot','Contact arm pivot pin',requires=('breaker.arm',),bevel=.00006)
    arm=g.box('_breaker_arm',(.030,.004,.002),'polished_steel',frame((-.007,-.017,.136)))
    bore(arm,pivot,.0026,.018)
    part(arm,'breaker.arm','Sprung breaker contact arm',requires=('breaker.arm_screw',),bevel=.00015)
    sleeve=g.cylinder('_arm_pivot_sleeve',.0025,.002,'bakelite',frame((-.020,-.017,.136)),inner=.0016)
    g.boolean(sleeve,g.cylinder('_insulating_pivot_flange',.004,.001,matrix=frame((-.020,-.017,.1345)),inner=.0016),'UNION')
    part(sleeve,'breaker.pivot_insulator','Breaker arm insulating pivot bush','bakelite',requires=('breaker.arm',),bevel=.00006)
    part(g.cylinder('_arm_top_insulator',.004,.001,'bakelite',frame((-.020,-.017,.1375)),inner=.0016),
         'breaker.pivot_washer','Breaker arm insulating thrust washer','bakelite',requires=('breaker.arm_screw',),bevel=.00006)
    g.fastener(aid+'.breaker.arm_screw',aid,frame((-.020,-.017,.138)),radius=.0012,head_radius=.0034,length=.009,
               requires=(aid+'.breaker.cover',))
    part(g.box('_breaker_rubbing_block',(.006,.009,.004),'bakelite',frame((.0075,-.010,.135))),
         'breaker.rubbing_block','Insulating cam rubbing block','bakelite',requires=('breaker.arm',),bevel=.0003)
    for tag,x in [('moving',.008),('fixed',.0106)]:
        contact=g.cylinder('_contact_button',.0018,.0018,'polished_steel',frame((x,-.017,.136),(1,0,0)))
        part(contact,'breaker.contact.'+tag,tag.title()+' breaker contact',requires=('breaker.arm',),bevel=.00008)
    part(g.box('_fixed_contact_bracket',(.008,.006,.008),'polished_steel',frame((.015,-.017,.135))),
         'breaker.fixed_bracket','Adjustable stationary contact bracket',requires=('breaker.fixed_screw',),bevel=.0002)
    bolt('breaker.fixed_screw',(.015,-.017,.140),radius=.0012,length=.010,requires=('breaker.cover',))
    spring=g.ribbon('_breaker_leaf_spring',[(-.020,-.020,.136),(-.018,-.026,.136),(-.006,-.028,.136),(.005,-.020,.136)],
                    .0015,.0003,'polished_steel',root)
    part(spring,'breaker.spring','Breaker arm return spring',requires=('breaker.arm_screw',),bevel=0,process='formed spring')
    cy=-.039;cz=.1385;clamp_screws=('condenser.clamp_screw.1','condenser.clamp_screw.2')
    condenser=g.cylinder('_condenser_can',.0065,.024,'machined_alloy',frame((0,cy,cz),(1,0,0)),inner=.0056)
    part(condenser,'condenser.can','Ignition condenser can','machined_alloy',requires=clamp_screws,bevel=.00012,process='drawn alloy')
    part(g.cylinder('_condenser_foil',.0054,.021,'bakelite',frame((0,cy,cz),(1,0,0))),
         'condenser.core','Rolled condenser dielectric and foil pack','bakelite',requires=('condenser.can',),bevel=.0001)
    for sign,tag in ((-1,'ground'),(1,'terminal')):
        mat='machined_alloy' if sign<0 else 'bakelite'
        end=g.cylinder('_condenser_end',.0064,.0015,mat,frame((sign*.0114,cy,cz),(1,0,0)))
        if sign>0:bore(end,(.0114,cy,cz),.0013,.006,axis=(1,0,0))
        part(end,'condenser.end.'+tag,'Condenser '+tag+' end',mat,requires=('condenser.can',),bevel=.00008)
    part(g.cylinder('_condenser_terminal',.0012,.006,'copper',frame((.0145,cy,cz),(1,0,0))),
         'condenser.terminal','Insulated condenser terminal','copper',requires=('condenser.end.terminal',),bevel=.00005)
    clamp=g.lathe('_condenser_clamp',[(-.004,.0073),(.004,.0073),(.004,.0066),(-.004,.0066)],
                  'polished_steel',frame((0,cy,cz),(1,0,0)),40,angle=math.radians(270),phase=-math.pi/4)
    g.boolean(clamp,g.box('_saddle_foot',(.040,.018,.001),matrix=frame((0,cy,.1315))),'UNION')
    for sign in (-1,1):
        g.boolean(clamp,g.box('_saddle_leg',(.008,.004,.0048),matrix=frame((0,cy+sign*.007,.1336))),'UNION')
    bore(clamp,(0,cy,cz),.0066,.029,axis=(1,0,0))
    for mod in list(breaker.modifiers):breaker.modifiers.remove(mod)
    for i,x in enumerate((-.017,.017)):
        g.boolean(breaker,g.cylinder('_condenser_mount_boss',.0025,.005,matrix=frame((x,cy,.1267))),'UNION')
        bore(breaker,(x,cy,.129),.00115,.013);bore(clamp,(x,cy,.132),.0015,.009)
        bolt(clamp_screws[i],(x,cy,.132),radius=.0013,length=.007,requires=('breaker.cover',))
    g.finish(breaker,.0001)
    part(clamp,'condenser.clamp','Condenser retaining saddle',requires=clamp_screws,bevel=.0001,process='formed sheet')
    breaker_cover=g.rounded_plate('_breaker_cover',.066,.054,.008,.007,'black_enamel',frame((0,-.023,.149)))
    for x in (-.034,.034):
        g.boolean(breaker_cover,g.cylinder('_cover_screw_lug',.0038,.008,matrix=frame((x,-.023,.149))),'UNION')
    g.boolean(breaker_cover,g.rounded_plate('_breaker_cover_cavity',.062,.050,.010,.005,matrix=frame((0,-.023,.1465))))
    breaker_screws=[]
    for mod in list(cover.modifiers):cover.modifiers.remove(mod)
    for i,x in enumerate((-.034,.034)):
        suffix=f'breaker.cover_screw.{i+1}';breaker_screws.append(suffix)
        bore(breaker_cover,(x,-.023,.149),.0016,.020);bore(cover,(x,-.023,.141),.0012,.015)
        bolt(suffix,(x,-.023,.153),radius=.0014,length=.012)
    part(breaker_cover,'breaker.cover','Breaker access cover','black_enamel',requires=breaker_screws,bevel=.00035,process='formed metal')

    cap=g.lathe('_distributor_cap',[(c['cap_bottom'],c['cap_radius']),(c['cap_top']-.007,c['cap_radius']),
        (c['cap_top'],c['cap_radius']-.006),(c['cap_top'],0),(c['cap_top']-.004,0),
        (c['cap_top']-.006,.0485),(c['cap_bottom'],.0485)],'bakelite',frame((0,d,0)),96)
    g.boolean(cap,g.cylinder('_brush_well_boss',.0055,.014,matrix=frame((0,d,.177))),'UNION')
    bore(cap,(0,d,.176),.0032,.016)
    cap_screws=[];connectors=[]
    for i in range(c['terminal_count']):
        a=math.tau*i/c['terminal_count'];x=c['terminal_circle']*math.cos(a);y=d+c['terminal_circle']*math.sin(a)
        bore(cap,(x,y,.181),.0031,.032)
        suffix=f'terminal.{i+1:02d}'
        terminal=g.cylinder('_distributor_terminal',.003,.0395,'copper',frame((x,y,.17675)),inner=.0015)
        part(terminal,suffix,'Distributor terminal '+str(i+1),'copper',requires=('distributor.cap',),bevel=.0001,process='turned conductor')
        tower=g.cylinder('_cable_tower',.0056,.017,'bakelite',frame((x,y,.188)),inner=.0032)
        part(tower,suffix+'.insulator','Lead socket insulator '+str(i+1),'bakelite',requires=(suffix+'.gland',),bevel=.0003,process='moulded insulation')
        gland=g.cylinder('_lead_gland',.007,.006,'polished_steel',frame((x,y,.196)),segments=6)
        bore(gland,(x,y,.196),.0036,.016)
        part(gland,suffix+'.gland','Shielded lead gland '+str(i+1),requires=(),bevel=.00012)
        connectors.append({'id':aid+'.'+suffix,'kind':'high_tension_lead','cylinder':c['firing_order'][i],
                           'terminal_number':i+1,'position_in_assembly':[x,y,.199],'axis_in_assembly':[0,0,1]})
    for mod in list(cover.modifiers):cover.modifiers.remove(mod)
    for i,a in enumerate((math.radians(70),math.radians(190),math.radians(310))):
        x=.052*math.cos(a);y=d+.052*math.sin(a);suffix=f'cap_screw.{i+1}';cap_screws.append(suffix)
        bore(cap,(x,y,.168),.0017,.05);bore(cover,(x,y,.136),.00135,.019)
        bore(cap,(x,y,.187),.0027,.018)
        bolt(suffix,(x,y,.178),length=.046,requires=())
    part(cap,'distributor.cap','Nine-terminal distributor block','bakelite',requires=cap_screws,bevel=.00035,process='moulded phenolic')
    cap['connectors']=json.dumps(connectors)
    g.finish(cover,.0005)
    rotor_disc=g.cylinder('_distributor_rotor',.020,.008,'bakelite',frame((0,d,.151)))
    bore(rotor_disc,(0,d,.148),.0041,.006)
    bore(rotor_disc,(.014,d,.149),.0009,.025,axis=(1,0,0))
    part(rotor_disc,'distributor.rotor','Distributor insulating rotor','bakelite',requires=('distributor.set_screw',),bevel=.00025,process='moulded phenolic')
    bolt('distributor.set_screw',(.020,d,.149),radius=.001,length=.016,axis=(1,0,0),requires=('distributor.cap',))
    # The high-voltage finger is insulated from the grounded spindle. A through
    # shaft nut in its centre would electrically short the distributor.
    finger=g.cylinder('_distributor_finger_pad',.009,.0012,'copper',frame((0,d,.1556)))
    g.boolean(finger,g.box('_distributor_finger',(.031,.005,.0012),matrix=frame((.0229,d,.1556))),'UNION')
    finger_screws=[]
    for i,x in enumerate((-.005,.005)):
        suffix=f'distributor.finger_screw.{i+1}';finger_screws.append(suffix)
        bore(finger,(x,d,.1556),.0011,.005)
        bolt(suffix,(x,d,.1562),radius=.001,length=.0045,requires=('distributor.cap',))
    part(finger,'distributor.finger','Insulated high-voltage rotor contact finger','copper',requires=finger_screws,bevel=.0001,process='stamped conductor')
    brush=g.cylinder('_hv_brush',.0025,.0156,'carbon',frame((0,d,.164)))
    part(brush,'distributor.brush','Spring-loaded coil-feed carbon brush','carbon',requires=('distributor.cap',),bevel=.0001)
    part(g.spring('_brush_spring',.002,.00035,.011,5,'polished_steel',frame((0,d,.172))),
         'distributor.brush_spring','Distributor brush spring',requires=('distributor.brush',),bevel=0,process='wound spring')
    part(g.cylinder('_coil_hv_terminal',.0034,.006,'copper',frame((0,d,.186))),
         'distributor.coil_terminal','High-voltage coil feed and spring seat','copper',requires=('distributor.cap',),bevel=.0001)
    for i,(x,outer,inner) in enumerate(((-.024,.0034,.0026),(.024,.0024,.001))):
        sleeve=g.cylinder('_feedthrough',outer,.010,'electrical_insulation',frame((x,-.041,.107)),inner=inner)
        part(sleeve,f'coil.feedthrough.{i+1}','Coil lead insulated feedthrough','electrical_insulation',requires=('bearing_plate',),bevel=.0001)
    build_leads(aid,root,body,cover,breaker,arm)
    if impulse:
        build_impulse(aid,root,body,shaft)
    return {'assembly':aid,'parts':len([p for p in g.PARTS if p.startswith(aid+'.')]),
            'distributor_to_rotor_ratio':-c['pinion_teeth']/c['distributor_teeth'],
            'distributor_speed_magnitude_to_crank':c['rotor_speed_to_crank']*c['pinion_teeth']/c['distributor_teeth'],
            'terminals':connectors,'impulse_coupling':impulse,'known_incomplete':['integrated fit and motion validation','impulse release/motion validation',
                 'external ignition harness','accessory mounting and drive integration','wear/labels/UVs/LODs']}


def build_leads(aid,root,housing,cover,breaker,arm):
    """Actual insulated routes and terminals; grounded case and live arm separated."""
    def frame(p,axis=(0,0,1)):return root@g.frame(p,axis)
    def part(obj,suffix,label,mat='electrical_insulation',requires=('breaker.cover',),bevel=.00005):
        g.register(obj,aid+'.'+suffix,aid,label,mat,requires=[aid+'.'+v for v in requires],process='insulated electrical assembly')
        if bevel:g.finish(obj,bevel)
        return obj
    def wire(suffix,label,points,radius,requires=('breaker.cover',)):
        # Fillet each polyline corner without overshooting the routed envelope.
        pts=[Vector(p) for p in points];smooth=[pts[0]]
        for i in range(1,len(pts)-1):
            reach=min(.004,(pts[i]-pts[i-1]).length*.3,(pts[i+1]-pts[i]).length*.3)
            a=pts[i]-(pts[i]-pts[i-1]).normalized()*reach
            b=pts[i]+(pts[i+1]-pts[i]).normalized()*reach
            for j in range(9):
                t=j/8;smooth.append((1-t)**2*a+2*(1-t)*t*pts[i]+t*t*b)
        smooth.append(pts[-1])
        obj=part(g.sweep('_'+suffix,smooth,radius,'electrical_insulation',root,sides=12),suffix,label,requires=requires,bevel=0)
        obj['connectors']=json.dumps([{'id':aid+'.'+suffix+'.'+tag,'kind':'electrical_terminal',
              'position_in_assembly':list(p)} for tag,p in (('a',pts[0]),('b',pts[-1]))])
        return obj
    for obj in (housing,cover,breaker,arm):
        for mod in list(obj.modifiers):obj.modifiers.remove(mod)
    # A distinct insulated plate passage keeps the primary lead away from the case.
    g.drill(breaker,(.023,-.042,.130),(0,0,1),.0015,.012,root)
    part(g.cylinder('_primary_plate_grommet',.0014,.0035,'bakelite',frame((.023,-.042,.130)),inner=.001),
         'wiring.primary_grommet','Primary lead breaker-plate grommet','bakelite')
    terminal=(-.010,-.017,.1375)
    g.drill(arm,terminal,(0,0,1),.0007,.006,root)
    part(g.cylinder('_live_arm_lug',.002,.001,'copper',frame(terminal),inner=.0009),
         'wiring.arm_lug','Insulated-arm primary and condenser terminal lug','copper',requires=('wiring.arm_screw',))
    g.fastener(aid+'.wiring.arm_screw',aid,frame((-.010,-.017,.138)),radius=.0008,length=.0027,requires=(aid+'.breaker.cover',))
    wire('wiring.primary','Coil primary to insulated breaker arm',
         [(.019,-.0495,.064),(.024,-.047,.078),(.024,-.041,.099),(.024,-.041,.113),
          (.023,-.042,.134),(.025,-.032,.140),(.024,-.023,.143),(-.010,-.023,.143),terminal],.0008)
    wire('wiring.condenser','Condenser to primary circuit',
         [(.0175,-.039,.1385),(.023,-.039,.140),(.025,-.030,.146),(-.010,-.026,.146),terminal],.0008)
    # Live P-lead post exits through a phenolic sleeve, not directly through metal.
    g.drill(cover,(.064,-.015,.137),(1,0,0),.0035,.025,root)
    part(g.cylinder('_p_lead_sleeve',.0034,.013,'bakelite',frame((.063,-.015,.137),(1,0,0)),inner=.0013),
         'wiring.p_insulator','Ignition grounding-lead insulated feedthrough','bakelite',requires=('gear_cover',))
    part(g.cylinder('_p_lead_terminal',.0012,.020,'copper',frame((.064,-.015,.137),(1,0,0))),
         'wiring.p_terminal','Ignition P-lead terminal','copper',requires=('gear_cover',))
    wire('wiring.p_lead','Breaker-arm to ignition grounding terminal',
         [terminal,(-.010,-.022,.141),(.012,-.027,.143),(.034,-.025,.139),(.054,-.015,.137)],.0008)
    # Secondary cable leaves through its own drilled gland and loops to the brush.
    g.drill(cover,(-.060,-.025,.136),(1,0,0),.0035,.027,root)
    part(g.cylinder('_hv_exit_sleeve',.0034,.015,'bakelite',frame((-.060,-.025,.136),(1,0,0)),inner=.0026),
         'wiring.hv_grommet','High-tension cable exit insulator','bakelite',requires=('gear_cover',))
    wire('wiring.secondary','Coil secondary to distributor brush terminal',
         [(-.019,-.053,.066),(-.024,-.050,.080),(-.024,-.041,.099),(-.024,-.041,.113),
          (-.047,-.032,.128),(-.055,-.025,.136),(-.072,-.025,.136),(-.077,-.003,.156),
          (-.073,.030,.191),(-.040,.0594,.216),(0,.0594,.216),(0,.0594,.189)],.0023,requires=('gear_cover',))
    part(g.cylinder('_hv_terminal_boot',.005,.010,'electrical_insulation',frame((0,.0594,.190)),inner=.0035),
         'wiring.hv_boot','Distributor coil-feed rubber boot',requires=('wiring.secondary',),bevel=.0003)
    # Both winding returns bond to the fixed core through a real screw terminal.
    g.drill(housing,(.0345,-.017,.039),(0,0,1),.0011,.009,root)
    wire('wiring.primary_ground','Primary winding earth tail',
         [(.019,-.0495,.047),(.027,-.044,.039),(.038,-.033,.034),(.039,-.019,.032),(.0345,-.017,.035)],.0007,requires=('bearing_plate',))
    wire('wiring.secondary_ground','Secondary winding earth tail',
         [(-.019,-.053,.048),(-.023,-.043,.036),(-.014,-.039,.026),(.024,-.033,.026),(.039,-.019,.029),(.0345,-.017,.035)],.0007,requires=('bearing_plate',))
    part(g.cylinder('_earth_lug',.003,.0008,'copper',frame((.0345,-.017,.035)),inner=.0013),
         'wiring.earth_lug','Winding earth terminal lug','copper',requires=('wiring.earth_screw',))
    g.fastener(aid+'.wiring.earth_screw',aid,frame((.0345,-.017,.0354)),radius=.0012,length=.009,requires=(aid+'.bearing_plate',))
    for obj,width in ((housing,.0006),(cover,.0005),(breaker,.0001),(arm,.00015)):g.finish(obj,width)


def build_impulse(magneto_id,root,housing,shaft):
    """Low-speed starting coupling: original spring/cam/flyweight arrangement.

    A static latched construction pose. Engine mounting and centrifugal release
    motion require native validation before an operating-mechanism claim.
    """
    aid=magneto_id+'.impulse';g.assembly(aid,'Magneto impulse starting coupling',magneto_id,root)
    def frame(p,axis=(0,0,1)):return root@g.frame(p,axis)
    def part(obj,suffix,label,requires=(),remove=(0,0,-1),material='polished_steel',bevel=.00015):
        g.register(obj,aid+'.'+suffix,aid,label,material,remove=remove,
                   requires=[aid+'.'+v for v in requires],process='machined or formed steel')
        if bevel:g.finish(obj,bevel)
        return obj
    cup=g.lathe('_impulse_body',[(-.046,.039),(-.017,.039),(-.017,.036),(-.042,.036),(-.042,.012),(-.046,.012)],
                'forged_steel',root,96)
    g.boolean(cup,g.cylinder('_impulse_drive_hub',.015,.020,matrix=frame((0,0,-.052))),'UNION')
    g.drill(cup,(0,0,-.047),(0,0,1),.00715,.019,root)
    for sign in (-1,1):
        g.boolean(cup,g.box('_impulse_drive_dog',(.008,.008,.007),matrix=frame((sign*.024,0,-.0475))),'UNION')
        g.boolean(cup,g.box('_latch_window',(.018,.025,.020),matrix=frame((0,sign*.040,-.024))))
    g.boolean(cup,g.box('_spring_outer_anchor_slot',(.004,.001,.026),matrix=frame((-.0365,0,-.0285))))
    part(cup,'body','Impulse drive cup, journal and drive dogs',requires=('shaft_nut',),material='forged_steel',bevel=.00035)
    cam=g.cylinder('_impulse_cam',.031,.004,'polished_steel',frame((0,0,-.030)))
    g.boolean(cam,g.cylinder('_impulse_cam_hub',.011,.012,matrix=frame((0,0,-.032))),'UNION')
    socket=g.cylinder('_tang_socket',.00715,.026,matrix=frame((0,0,-.030)))
    g.boolean(socket,g.box('_socket_flats',(.04,.0083,.028),matrix=frame((0,0,-.030))),'INTERSECT')
    g.boolean(cam,socket)
    g.boolean(cam,g.box('_spring_inner_anchor_slot',(.004,.001,.015),matrix=frame((.011,0,-.0325))))
    weight_bolts=[]
    for i,sign in enumerate((1,-1)):
        angle=0 if sign==1 else math.pi
        weight=g.lathe('_impulse_flyweight',[(-.0015,.033),(.0015,.033),(.0015,.022),(-.0015,.022)],
                       'forged_steel',frame((0,0,-.0258)),48,angle=math.radians(115),phase=angle-math.radians(15))
        g.boolean(weight,g.cylinder('_flyweight_eye',.0055,.003,matrix=frame((sign*.024,0,-.0258))),'UNION')
        g.boolean(weight,g.box('_flyweight_latch',(.009,.007,.003),matrix=frame((0,sign*.036,-.0258))),'UNION')
        g.drill(weight,(sign*.024,0,-.0258),(0,0,1),.00255,.015,root)
        g.drill(weight,(0,sign*.039,-.0258),(0,0,1),.0021,.015,root)
        g.drill(cam,(sign*.024,0,-.030),(0,0,1),.0021,.012,root)
        suffix=f'flyweight.{i+1}';bid=f'pivot_bolt.{i+1}';weight_bolts.append(bid)
        part(weight,suffix,'Impulse latch flyweight '+str(i+1),requires=(bid,'body'),material='forged_steel')
        g.fastener(aid+'.'+bid,aid,frame((sign*.024,0,-.0235)),radius=.0024,length=.0085,requires=(aid+'.body',))
        washer=g.cylinder('_flyweight_washer',.0045,.0006,'polished_steel',frame((sign*.024,0,-.0239)),inner=.0025)
        part(washer,f'pivot_washer.{i+1}','Flyweight thrust washer '+str(i+1),requires=(bid,),bevel=.00006)
        for mod in list(housing.modifiers):housing.modifiers.remove(mod)
        g.drill(housing,(0,sign*.039,.001),(0,0,1),.0017,.016,root)
        stop=g.cylinder('_impulse_stop_pin',.0018,.035,'polished_steel',frame((0,sign*.039,-.011)))
        part(stop,f'stop_pin.{i+1}','Fixed low-speed latch stop '+str(i+1),requires=('body',),bevel=.00008)
    g.finish(housing,.0006)
    part(cam,'cam','Impulse output cam and spring anchor',requires=weight_bolts+['shaft_nut','body'])
    points=[(.0105,0,-.038)]
    for i in range(241):
        a=5*math.pi*i/240;r=.012+.020*i/240
        points.append((r*math.cos(a),r*math.sin(a),-.038))
    points.append((-.0365,0,-.038))
    part(g.ribbon('_impulse_spring',points,.005,.00065,'polished_steel',root),
         'spring','Wound flat impulse spring with anchor tongues',requires=('body','cam'),bevel=0)
    g.fastener(aid+'.shaft_nut',aid,frame((0,0,-.021)),radius=.007,kind='nut')
    shaft['remove_after']=json.dumps(json.loads(shaft['remove_after'])+[aid+'.cam'])
