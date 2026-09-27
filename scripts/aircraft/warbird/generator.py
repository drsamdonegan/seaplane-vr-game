"""Original serviceable four-pole generator construction, through Blender MCP.

The source includes the inspectable magnetic/mechanical layout and continuous lap
coils. Electrical sizing, final winding review and installation remain unfinished.
"""
import json
import math
from pathlib import Path
from mathutils import Matrix, Vector
from . import geometry as g
from . import generator_layout


def load_config():
    return json.loads(Path(__file__).with_name('generator.json').read_text(encoding='utf-8'))


def build(matrix=None):
    c=load_config();root=matrix if matrix is not None else Matrix.Identity(4)
    aid='powerplant.electrical.generator'
    g.assembly(aid,'Engine-driven brushed DC generator','powerplant',root)
    def frame(p=(0,0,0),axis=(0,0,1),tangent=None):return root@g.frame(p,axis,tangent)
    def part(obj,name,label,mat='polished_steel',requires=(),axis=(0,0,1),bevel=.0002,process='machined',connectors=()):
        g.register(obj,aid+'.'+name,aid,label,mat,remove=axis,
                   requires=[aid+'.'+p for p in requires],process=process,connectors=connectors)
        if bevel:g.finish(obj,bevel)
        return obj
    def bore(obj,p,r,length,axis=(0,0,1)):return g.drill(obj,p,axis,r,length,root)
    def bolt(name,p,r=.002,length=.018,axis=(0,0,1),requires=()):
        return g.fastener(aid+'.'+name,aid,frame(p,axis),radius=r,length=length,
                          requires=[aid+'.'+p for p in requires])
    def ring(name,r,z0,z1,inner=0,mat='polished_steel'):
        return g.cylinder(name,r,z1-z0,mat,frame((0,0,(z0+z1)/2)),inner=inner)
    def polar(a,r,z):return Vector((r*math.cos(a),r*math.sin(a),z))

    body=ring('_generator_yoke',c['body_radius'],c['body_front_z'],c['body_rear_z'],
              c['body_inner_radius'],'black_enamel')
    # The bolt circle sits outside the casing so hardware and a socket can
    # withdraw axially while the generator remains assembled.
    front=g.lathe('_generator_drive_end',[(0,c['flange_radius']),
                   (c['flange_thickness'],c['flange_radius']),
                   (c['flange_thickness'],c['body_radius']),(.026,c['body_radius']),
                   (.026,.0639),(.022,.0639),(.022,.025),(.019,.0171),(0,.0171)],'cast_alloy',root,96)
    rear=g.lathe('_generator_brush_end',[(.2002,.070),(.258,.070),(.267,.060),(.276,.030),
                  (.276,.0171),(.261,.0171),(.252,.0639),(.2002,.0639)],'cast_alloy',root,96)
    # Axial housing tie rods sit between field poles, inside dedicated side bores.
    tie_rods=[]
    for i in range(4):
        a=math.radians(45+90*i);p=polar(a,.067,.259)
        name=f'tie_rod.{i+1}';tie_rods.append(name)
        bore(front,(p.x,p.y,.019),.00225,.026)
        bore(body,(p.x,p.y,.115),.00265,.194)
        bore(rear,(p.x,p.y,.231),.00265,.074)
        bore(rear,(p.x,p.y,.274),.0044,.030)
        bolt(name,p,r=.0025,length=.245)
    mounts=[]
    for i in range(c['mount_bolt_count']):
        a=math.tau*i/c['mount_bolt_count'];p=polar(a,c['mount_bolt_circle'],c['flange_thickness'])
        bore(front,p,c['mount_bolt_radius']*1.08,.020)
        mounts.append({'id':aid+f'.mount.{i+1}','kind':'accessory_pad_hole',
                       'position_local':[p.x,p.y,0],'axis_local':[0,0,-1],
                       'mate':'powerplant.accessory.generator.mount.'+str(i+1)})
    # Each end frame supports an independently removable bearing cartridge.
    for tag,z in (('front',c['bearing_front_z']),('rear',c['bearing_rear_z'])):
        bearing=ring('_generator_bearing',c['bearing_radius'],z-c['bearing_width']/2,
                     z+c['bearing_width']/2,c['shaft_radius']+.0001)
        part(bearing,'bearing.'+tag,tag.title()+' sealed bearing cartridge',
             requires=('end.'+tag,'drive_coupling') if tag=='front' else ('end.rear',),
             bevel=.0001,process='assembled sealed ball bearing')
    shaft=ring('_generator_shaft',c['shaft_radius'],c['shaft_front_z'],c['shaft_rear_z'])
    for sign in (-1,1):
        g.boolean(shaft,g.box('_drive_tang_flat',(.030,.012,c['drive_tang_length']+.0002),
                             matrix=frame((0,sign*.009,c['shaft_front_z']+c['drive_tang_length']/2-.0001))))
    key_p=(.0086,0,.092)
    g.boolean(shaft,g.box('_armature_keyway',(.0032,.0032,.046),matrix=frame(key_p)))
    part(shaft,'shaft','Ground armature shaft and drive tang',requires=('armature.core','armature.key','end.front','end.rear'),
         bevel=.0001,connectors=({'id':aid+'.drive','kind':'drive_tang',
                                 'position_local':[0,0,c['shaft_front_z']],
                                 'axis_local':[0,0,-1],'mate':aid+'.drive_coupling'},))
    # Back-to-back blind tang sockets keep the two drive shafts axially separated.
    # Their central steel web transfers torque; the sockets do not cut through it.
    coupling=ring('_generator_coupling',c['coupling_radius'],c['coupling_front_z'],c['coupling_rear_z'])
    for tag,r,z0,z1 in (('accessory',.01215,c['coupling_front_z']-.0002,-.0308),
                        ('generator',.00915,c['shaft_front_z']-.0002,c['coupling_rear_z']+.0002)):
        socket=ring('_coupling_socket_'+tag,r,z0,z1)
        g.boolean(socket,g.box('_coupling_slot_flats',(.030,c['coupling_socket_width'],z1-z0+.002),
                               matrix=frame((0,0,(z0+z1)/2))),'INTERSECT')
        g.boolean(coupling,socket)
    part(coupling,'drive_coupling','Removable double-tang generator drive coupling',
         axis=(0,0,-1),bevel=.0001,connectors=({'id':aid+'.coupling.input','kind':'blind_drive_tang_socket',
                'position_local':[0,0,c['coupling_front_z']],'axis_local':[0,0,-1],
                'mate':'powerplant.accessory.generator.output'},))
    part(g.box('_armature_key',(.003,.003,.045),'polished_steel',frame(key_p)),
         'armature.key','Armature parallel key',requires=('armature.core',),axis=(1,0,0),bevel=.00005)

    # Pole shoes, each of their field coils and pole screws remain separate.
    pole_screws=[]
    zmid=(c['pole_front_z']+c['pole_rear_z'])/2
    for i in range(c['pole_count']):
        a=math.tau*i/c['pole_count'];radial=Vector((math.cos(a),math.sin(a),0))
        pole=g.lathe('_field_pole_shoe',[(c['pole_front_z'],c['pole_outer_radius']),
             (c['pole_rear_z'],c['pole_outer_radius']),(c['pole_rear_z'],c['pole_inner_radius']),
             (c['pole_front_z'],c['pole_inner_radius'])],'magnetic_steel',root,48,
             angle=math.radians(c['pole_arc_degrees']),phase=a-math.radians(c['pole_arc_degrees'])/2)
        g.boolean(pole,g.box('_pole_core',(.094,.018,.016),
                            matrix=frame(polar(a,.056,zmid),radial,(0,0,1))),'UNION')
        screws=[]
        for j,z in enumerate((.090,.158)):
            name=f'field.{i+1}.screw.{j+1}';screws.append(name);pole_screws.append(name)
            p=polar(a,.0695,z)
            bore(body,p,.0027,.020,radial);bore(pole,polar(a,.059,z),.0022,.018,radial)
            # Counterbored flat seats avoid burying heads in the curved yoke.
            bore(body,polar(a,.074,z),.0044,.010,radial)
            bolt(name,p,r=.0025,length=.014,axis=radial)
        part(pole,f'field.{i+1}.pole','Field pole '+str(i+1)+' and curved shoe','magnetic_steel',
             requires=screws+['armature.core'],axis=-radial,bevel=.00015,process='laminated pole stack')
        coil_frame=frame(polar(a,.056,zmid),radial,(0,0,1))
        bobbin=g.rounded_plate('_field_coil_former',.098,.022,.010,.002,
                               'insulating_fibre',coil_frame,wall=.001)
        part(bobbin,f'field.{i+1}.former','Field coil '+str(i+1)+' insulating former','insulating_fibre',
             requires=(f'field.{i+1}.pole',f'field.{i+1}.winding'),axis=-radial,bevel=.00008)
        winding=g.rounded_plate('_field_coil',.116,.040,.010,.006,
                               'generator_varnish',coil_frame,wall=.008)
        part(winding,f'field.{i+1}.winding','Field coil '+str(i+1)+' insulated winding pack','generator_varnish',
             requires=(f'field.{i+1}.wrap',),axis=-radial,bevel=.0002,process='wound and varnished')
        wrap=g.rounded_plate('_field_wrap',.1184,.0424,.0102,.0068,
                             'insulating_fibre',coil_frame,wall=.001)
        part(wrap,f'field.{i+1}.wrap','Field coil '+str(i+1)+' outer insulating wrap','insulating_fibre',
             requires=(f'field.{i+1}.pole',),axis=-radial,bevel=.0001,process='insulating tape')

    # Slotted drum armature: distinct insulating liners and retaining wedges.
    core=ring('_armature_laminations',c['armature_radius'],c['armature_front_z'],
              c['armature_rear_z'],c['shaft_radius']+.0001,'magnetic_steel')
    g.boolean(core,g.box('_armature_core_keyway',(.0032,.0032,.046),matrix=frame(key_p)))
    slot_ids=[];coil_ids=[]
    n=c['armature_slot_count'];pitch=math.tau/n
    z0=c['armature_front_z'];z1=c['armature_rear_z']
    routes=generator_layout.coil_paths(c)
    for i in range(n):
        a=i*pitch;radial=Vector((math.cos(a),math.sin(a),0))
        slot_frame=frame(polar(a,.039,(z0+z1)/2),radial,(0,0,1))
        g.boolean(core,g.box('_armature_slot',(z1-z0+.002,c['armature_slot_width'],.010),matrix=slot_frame))
        # Folded U-channel insulation, open axially where the coil exits the slot.
        # A closed rectangular tube would put end walls through both conductors.
        liner=g.box('_slot_liner',(z1-z0+.0004,c['armature_slot_width']-.0002,.0088),
                    'insulating_fibre',slot_frame)
        g.boolean(liner,g.box('_slot_liner_inside',(z1-z0+.003,c['armature_slot_width']-.0007,.010),
                             matrix=frame(polar(a,.03985,(z0+z1)/2),radial,(0,0,1))))
        liner_id=f'armature.slot.{i+1:02d}.liner';slot_ids.append(liner_id)
        other_coil=(i-c['coil_pitch_slots'])%n+1
        part(liner,liner_id,'Armature slot '+str(i+1)+' insulating liner','insulating_fibre',
             requires=(f'armature.coil.{i+1:02d}',f'armature.coil.{other_coil:02d}'),
             axis=radial,bevel=.00004,process='folded insulating sheet')
        wedge=g.box('_slot_wedge',(z1-z0,.0038,.001),'insulating_fibre',
                    frame(polar(a,.0425,(z0+z1)/2),radial,(0,0,1)))
        part(wedge,f'armature.slot.{i+1:02d}.wedge','Armature slot '+str(i+1)+' fibre retaining wedge',
             'insulating_fibre',requires=('end.rear',),bevel=.00004)
        # Continuous two-turn lap coils with separate, insulated end-turn layers.
        winding=g.sweep('_armature_coil',routes[i],c['coil_route_radius'],'generator_varnish',root,sides=12)
        winding.data.materials.append(g.MATERIALS['copper'])
        for face in winding.data.polygons[-2:]:face.material_index=1
        coil_id=f'armature.coil.{i+1:02d}';coil_ids.append(coil_id)
        paired=(i+c['coil_pitch_slots'])%n+1
        part(winding,coil_id,'Armature two-turn lap coil '+str(i+1),'generator_varnish',
             requires=(f'armature.slot.{i+1:02d}.wedge',f'armature.slot.{paired:02d}.wedge','commutator.clamp'),
             bevel=0,process='wound insulated copper')
        winding['turn_count']=c['coil_turns']
        winding['geometry_stage']='construction_review'
    part(core,'armature.core','Slotted drum armature lamination stack','magnetic_steel',
         requires=['end.rear','bearing.rear','commutator.hub',*coil_ids],bevel=.00008,process='stacked insulated steel laminations')

    # Copper commutator sectors are insulated from one another and the steel hub.
    z0=c['commutator_front_z'];z1=c['commutator_rear_z']
    part(ring('_commutator_hub',.0158,z0-.005,z1+.005,c['shaft_radius']+.0001),
         'commutator.hub','Commutator steel hub',requires=('commutator.sleeve','bearing.rear'),bevel=.0001)
    part(ring('_commutator_sleeve',.0169,z0-.001,z1+.001,.0159,'mica'),
         'commutator.sleeve','Commutator mica insulating sleeve','mica',
         requires=['commutator.insulator.front','commutator.insulator.rear',
                   *[f'commutator.bar.{i+1:02d}' for i in range(n)]],bevel=.00005)
    for i in range(n):
        a=i*pitch+c['commutator_gap_radians']/2
        seg=g.lathe('_commutator_bar',[(z0,c['commutator_radius']),(z1,c['commutator_radius']),
                    (z1,c['commutator_inner_radius']),(z0,c['commutator_inner_radius'])],
                    'copper',root,12,angle=pitch-c['commutator_gap_radians'],phase=a)
        part(seg,f'commutator.bar.{i+1:02d}','Copper commutator bar '+str(i+1),'copper',
             requires=('commutator.clamp',f'armature.coil.{i+1:02d}',f'armature.coil.{(i-1)%n+1:02d}'),
             axis=(math.cos(a),math.sin(a),0),bevel=.00006)
        mica=g.lathe('_commutator_mica',[(z0,.0313),(z1,.0313),(z1,.017),(z0,.017)],
                     'mica',root,2,angle=c['commutator_gap_radians']*.96,phase=i*pitch-c['commutator_gap_radians']*.48)
        part(mica,f'commutator.mica.{i+1:02d}','Commutator mica separator '+str(i+1),'mica',
             requires=('commutator.clamp',),bevel=0)
    for tag,z in (('front',z0-.0015),('rear',z1+.0015)):
        part(ring('_commutator_end_insulator',.032,z-.0014,z+.0014,.0159,'mica'),
             'commutator.insulator.'+tag,'Commutator '+tag+' insulating ring','mica',
             requires=('commutator.clamp',),bevel=.00005)
    part(ring('_commutator_clamp',.027,z1+.003,z1+.006,.0091),
         'commutator.clamp','Commutator threaded clamping collar',requires=('end.rear',),bevel=.0001)

    brushes=[]
    for i in range(4):
        a=math.radians(c['brush_angle_degrees']+90*i);radial=Vector((math.cos(a),math.sin(a),0))
        z=.223;brush_frame=frame(polar(a,c['brush_center_radius'],z),radial,(0,0,1))
        brush=g.box('_carbon_brush',(c['brush_depth'],c['brush_width'],c['brush_radial_length']),
                    'carbon',brush_frame)
        bore(brush,(0,0,z),c['commutator_radius']+.00003,.030)
        name=f'brush.{i+1}';brushes.append(name)
        part(brush,name,'Replaceable carbon brush '+str(i+1),'carbon',
             requires=(name+'.spring',),axis=radial,bevel=.00005)
        holder=g.rounded_plate('_brush_holder',.014,.013,.017,.0015,'bronze',
                               frame(polar(a,.044,z),radial,(0,0,1)),wall=.0018)
        tangent=Vector((-math.sin(a),math.cos(a),0))
        anchor=polar(a,.053,z)+tangent*.010
        g.boolean(holder,g.box('_brush_holder_lug',(.014,.012,.003),
                              matrix=frame(anchor,radial,(0,0,1))),'UNION')
        bore(holder,anchor,.00175,.008,radial)
        part(holder,name+'.holder','Brush '+str(i+1)+' sliding holder','bronze',
             requires=(name+'.holder_screw',name),axis=radial,bevel=.00008)
        support=g.box('_brush_support',(.017,.014,.011),'insulating_fibre',
                      frame(polar(a,.060,z)+tangent*.010,radial,(0,0,1)))
        bore(support,polar(a,.060,z)+tangent*.010,.0022,.018,radial)
        part(support,name+'.insulator','Brush '+str(i+1)+' insulated support','insulating_fibre',
             requires=(name+'.holder',),axis=radial,bevel=.0002)
        bore(rear,polar(a,.067,z)+tangent*.010,.0022,.018,radial)
        bolt(name+'.holder_screw',polar(a,.068,z)+tangent*.010,r=.002,length=.017,axis=radial,requires=('brush_band',))
        spring_points=[tuple(polar(a,.061,z-.006)+tangent*.010),tuple(polar(a,.058,z-.010)),
                       tuple(polar(a,.049,z-.009)),tuple(polar(a,.045,z))]
        spring=g.ribbon('_brush_spring',spring_points,.006,.00035,'polished_steel',root,
                        width_axis=(-math.sin(a),math.cos(a),0))
        part(spring,name+'.spring','Brush '+str(i+1)+' pressure spring',requires=(name+'.holder_screw',),
             axis=radial,bevel=0,process='formed spring steel')
        pigtail=g.sweep('_brush_pigtail',[tuple(polar(a,.043,.226)),tuple(polar(a+.14,.050,.239)),
                                        tuple(polar(a+.15,.059,.239))],.0008,'copper',root,sides=10)
        part(pigtail,name+'.pigtail','Brush '+str(i+1)+' flexible copper pigtail','copper',
             requires=(name,),axis=radial,bevel=0,process='braided copper')
        # Windows sit between the holding pillars, under a removable brush band.
        wa=a+math.pi/4
        cut=g.lathe('_brush_window',[(.210,.074),(.240,.074),(.240,.060),(.210,.060)],
                    matrix=root,segments=18,angle=math.radians(44),phase=wa-math.radians(22))
        g.boolean(rear,cut)
    band=g.lathe('_brush_service_band',[(.205,.0716),(.247,.0716),(.247,.0705),(.205,.0705)],
                 'black_enamel',root,128,angle=math.radians(350),phase=math.radians(5))
    part(band,'brush_band','Removable brush inspection band','black_enamel',
         requires=('brush_band.screw',),axis=(1,0,0),bevel=.00015,process='formed steel')
    # Clamp closure is a separate service fastener; receiving ears are integral.
    for sign in (-1,1):
        for mod in list(band.modifiers):band.modifiers.remove(mod)
        g.boolean(band,g.box('_brush_band_ear',(.011,.002,.009),
                            matrix=frame((.074,sign*.006,.242))),'UNION')
    bore(band,(.074,0,.242),.0018,.025,(0,1,0))
    bolt('brush_band.screw',(.074,.008,.242),r=.0016,length=.017,axis=(0,1,0))
    g.finish(band,.00015)
    part(front,'end.front','Drive-end frame and mounting flange','cast_alloy',
         requires=tie_rods,axis=(0,0,-1),bevel=.0005,process='cast and bored',connectors=mounts)
    part(rear,'end.rear','Commutator end frame with inspection windows','cast_alloy',
         requires=[*tie_rods,*brushes,'brush_band'],bevel=.0005,process='cast and bored')
    part(body,'field_frame','Magnetic field yoke and generator casing','black_enamel',
         requires=['end.front','end.rear',*pole_screws],bevel=.00035,process='machined magnetic steel')
    return {'assembly':aid,'design':c['design'],'known_incomplete':c['known_incomplete'],
            'part_count':len([pid for pid in g.PARTS if pid.startswith(aid+'.')])}
