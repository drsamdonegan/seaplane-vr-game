"""Correct inherited head interfaces in a fresh preserved engine candidate.

Original estimated service geometry, not a rated engine or manufacturing drawing.
"""
import hashlib
import json
from pathlib import Path
import bpy
from mathutils import Vector
from . import geometry as g
from . import engine_integration,author,induction

BASE=Path('D:/SeaplaneVR-Assets/aircraft/warbird-v001')
def config():return json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))
def machine(obj):
    for mod in list(obj.modifiers):obj.modifiers.remove(mod)
def replace(obj,temporary,material,width):
    machine(obj);obj.data=temporary.data;bpy.data.objects.remove(temporary,do_unlink=True)
    obj['material_role']=material;g.finish(obj,width)

def build(output):
    c=config();e=author.load_config();cy=e['cylinder'];out=Path(output);out.mkdir(parents=True,exist_ok=True)
    source=BASE/c['source']
    if hashlib.sha256(source.read_bytes()).hexdigest()!=c['sha256']:raise ValueError('Reviewed source changed')
    bpy.ops.wm.open_mainfile(filepath=str(source))
    studio=bpy.data.collections.get('Review studio')
    if studio:
        for obj in list(studio.objects):bpy.data.objects.remove(obj,do_unlink=True)
    engine_integration.restore_registry()
    aid='powerplant.cylinder.01';p=aid+'.';head=g.PARTS[p+'head']
    head.data=head.data.copy()
    # Preserve the existing cast-fin radii before machining. Applying a global
    # bevel after cutting the pockets rounds their support corners into inserts.
    bpy.context.view_layer.objects.active=head
    for mod in list(head.modifiers):bpy.ops.object.modifier_apply(modifier=mod.name)
    root=g.ASSEMBLIES[aid].matrix_world.copy()
    changed={'head':('cast_alloy',0)};added=[];records=[]
    for tag,r in zip(('intake','exhaust'),cy['valve_head_radii']):
        valve=g.PARTS[p+tag+'.valve'];vm=valve.matrix_world.copy();outer=r+c['seat_outer_allowance']
        # Complementary 45-degree faces retain the original stem/rocker datum.
        profile=[(-.002,r-.0005),(-.0015,r),(.001,r),(.004,r-.003),(.010,.011),
                 (.015,cy['valve_stem_radius']),(cy['valve_stem_length'],cy['valve_stem_radius']),
                 (cy['valve_stem_length'],0),(-.002,0)]
        replace(valve,g.lathe('_corrected_valve',profile,'polished_steel',vm,c['segments']),'polished_steel',.00004)
        seat_profile=[(c['seat_bottom'],outer),(c['seat_back'],outer),(c['seat_back'],r-.004),
                      (.004,r-.003),(.001,r),(c['seat_bottom'],r+.0005)]
        seat=g.PARTS[p+tag+'.seat']
        replace(seat,g.lathe('_ground_valve_seat',seat_profile,'forged_steel',vm,c['segments']),'forged_steel',.00004)
        seat['removal_vector_local']=[0.0,0.0,-1.0]
        seat['removal_vector_in_assembly']=list(-(root.to_3x3().inverted()@vm.to_3x3().col[2]).normalized())
        seat['manufacturing_process']='Pressed steel insert with ground 45-degree face; nominal mesh inspection clearance'
        # The legacy side ports cut away portions of the insert's backing land.
        # Restore an integral annular support behind the seat, with an open throat
        # that joins the port above the land rather than breaking through it.
        g.boolean(head,g.cylinder('_integral_valve_seat_backing',outer+.0015,c['seat_support_depth']+.001,
                  'cast_alloy',vm@g.frame((0,0,c['seat_back']+(c['seat_support_depth']-.001)/2)),
                  inner=r-.005,segments=c['segments']),'UNION')
        for radius,z0,z1 in ((r+.00015,-.007,.0006),
                            (outer+c['seat_pocket_clearance'],-.012,c['seat_back']),
                            (r-.004+.00015,c['seat_back']-.0001,.027)):
            g.boolean(head,g.cylinder('_valve_receiving_pocket',radius,z1-z0,
                      matrix=vm@g.frame((0,0,(z0+z1)/2)),segments=c['segments']))
        changed[tag+'.valve']=('polished_steel',.00004);changed[tag+'.seat']=('forged_steel',.00004)
        records.append({'valve':tag,'face_angle_degrees':45,'face_axial_range_m':[.001,.004],
                        'nominal_radial_pocket_clearance_m':c['seat_pocket_clearance'],
                        'seat_back_m':c['seat_back'],'stem_tip_m':cy['valve_stem_length']})
    for i in (1,2):
        plug=g.PARTS[p+f'spark_plug.{i}'];pm=plug.matrix_world.copy();t=c['plug_washer_thickness']
        # Integral stock supports the insert; stepped receiving bores and an
        # open recess clear the entire plug body through the surrounding fins.
        g.boolean(head,g.cylinder('_integral_plug_boss',c['plug_boss_radius'],.017,
                  'cast_alloy',pm@g.frame((0,0,-.0085)),segments=c['segments']),'UNION')
        for radius,z0,z1 in ((.00705,-.030,.085),
                            (c['plug_bushing_body_radius']+.00015,c['plug_bushing_bottom'],c['plug_flange_bottom']+.0001),
                            (c['plug_bushing_flange_radius']+.00015,c['plug_flange_bottom'],.0001),
                            (c['plug_well_radius'],0,.085)):
            g.boolean(head,g.cylinder('_spark_plug_receiving_bore',radius,z1-z0,
                      matrix=pm@g.frame((0,0,(z0+z1)/2)),segments=c['segments']))
        bushing=g.lathe('_spark_plug_bushing',[(c['plug_bushing_bottom'],c['plug_bushing_body_radius']),
                       (c['plug_flange_bottom'],c['plug_bushing_body_radius']),
                       (c['plug_flange_bottom'],c['plug_bushing_flange_radius']),
                       (0,c['plug_bushing_flange_radius']),(0,c['plug_bushing_bore_radius']),
                       (c['plug_bushing_bottom'],c['plug_bushing_bore_radius'])],'bronze',pm,c['segments'])
        suffix=f'spark_plug_bushing.{i}'
        g.register(bushing,p+suffix,aid,'Spark plug threaded bushing','bronze',requires=(p+f'spark_plug.{i}',),process='Pressed and threaded insert')
        g.finish(bushing,.00004);added.append(suffix)
        washer=g.cylinder('_spark_plug_sealing_washer',.0109,t,'copper',pm@g.frame((0,0,t/2)),
                          inner=c['plug_bushing_bore_radius'],segments=c['segments'])
        suffix=f'spark_plug_gasket.{i}'
        g.register(washer,p+suffix,aid,'Spark plug sealing washer','copper',requires=(p+f'spark_plug.{i}',),process='Crush sealing washer')
        added.append(suffix)
        body=g.lathe('_seated_spark_plug',[(-.016,.0068),(t,.0068),(t,.010),(t+.008,.010),
                     (t+.008,.0055),(t+.030,.0055),(t+.035,.0035),(t+.038,.0035),(t+.038,0),(-.016,0)],
                     'ceramic',pm,96)
        body.data.materials.append(g.MATERIALS['polished_steel'])
        for poly in body.data.polygons:
            if poly.center.z<t+.009 or poly.center.z>t+.031:poly.material_index=1
        replace(plug,body,'ceramic',.00012);changed[f'spark_plug.{i}']=('ceramic',.00012)
    induction.clean_wires(head);g.finish(head,0)
    # Identical manufactured components share geometry, while every service part
    # keeps its own identity and placement in its own cylinder assembly.
    for n in range(2,10):
        target=f'powerplant.cylinder.{n:02d}';transform=g.ASSEMBLIES[target].matrix_world@root.inverted()
        for suffix,(material,width) in changed.items():
            obj=g.PARTS[target+'.'+suffix];template=g.PARTS[p+suffix]
            machine(obj);obj.data=template.data;obj['material_role']=material;g.finish(obj,width)
            if suffix.endswith('.seat'):
                obj['removal_vector_local']=list(template['removal_vector_local'])
                obj['removal_vector_in_assembly']=list(template['removal_vector_in_assembly'])
                obj['manufacturing_process']=template['manufacturing_process']
        for suffix in added:
            template=g.PARTS[p+suffix];obj=template.copy();obj.parent=None
            g.collection('Service parts').objects.link(obj);obj.matrix_world=transform@template.matrix_world
            g.register(obj,target+'.'+suffix,target,template['label'],template['material_role'],
                       requires=[d.replace(aid,target) for d in json.loads(template['remove_after'])],
                       process=template['manufacturing_process'])
            obj['shared_geometry_template_id']=p+suffix
    g.ASSEMBLIES['powerplant']['known_unresolved_head_contacts']='Corrected head candidate; see focused seat/plug contact and clearance reports. Full valve-cycle dynamics remain unvalidated.'
    summary=g.export_manifest(out/'head-fit-manifest.json',{
        'source_files':[{'path':str(source),'sha256':c['sha256']}],'valve_interfaces':records,
        'new_parts_per_cylinder':added,
        'known_incomplete':['Full moving valve train, sealing compression, heat transfer and rated operation are not accepted.',
                            'Induction impeller/drive and carburetor inlet remain unfinished.',
                            'Starter, ignition wiring, complete fuel/oil/electrical/cooling installation and engine mounts remain incomplete.',
                            'Whole-aircraft construction, finish, UVs, runtime LODs and Unreal integration remain incomplete.']})
    path=out/'Warbird-engine-head-fit.blend';bpy.ops.wm.save_as_mainfile(filepath=str(path))
    return {**summary,'source':str(path)}
