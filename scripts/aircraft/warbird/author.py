"""MCP entry points; source generation, inspection, and staged studio review."""
import json
import math
from pathlib import Path
import bpy
from mathutils import Matrix, Vector
from . import geometry as g
from . import cylinder
from . import mechanism
from . import crankcase
from . import timing
from . import magneto
from . import accessory
from . import generator
from . import oil_pump


def load_config():
    return json.loads(Path(__file__).with_name('engine.json').read_text(encoding='utf-8'))


def build(output, mode='cylinder'):
    """Reset only the dedicated, previously inspected asset session."""
    c=load_config();out=Path(output);out.mkdir(parents=True,exist_ok=True)
    def progress(stage,**fields):
        (out/'build-progress.json').write_text(json.dumps({'stage':stage,**fields},indent=2),encoding='utf-8')
    progress('starting')
    bpy.ops.wm.read_homefile(use_empty=True,use_factory_startup=True)
    bpy.context.scene.unit_settings.system='METRIC'
    bpy.context.scene.unit_settings.scale_length=1
    g.reset_registry();g.make_materials(c['finish'])
    g.assembly('powerplant','Nine-cylinder radial engine')
    if mode!='cylinder':
        crankcase.build(c);progress('crankcase_complete')
    numbers=range(1,10) if mode=='engine' else [1]
    _,_,_,kinematics=mechanism.positions(c)
    template_pin=kinematics[0]['pin'].length
    cylinder_records=[cylinder.build(c,1,template_pin)]
    progress('cylinder_template_complete')
    for n in list(numbers)[1:]:
        cylinder_records.append(cylinder.instantiate(c,n,kinematics[n-1]['pin'].length,template_pin))
    progress('cylinders_complete',parts=len(g.PARTS))
    timing_record=None
    if mode=='engine':
        mechanism.build(c)
        progress('crank_and_rods_complete',parts=len(g.PARTS))
        timing_record=timing.build(c)
        progress('timing_complete',parts=len(g.PARTS))
    summary=g.export_manifest(out/'engine-manifest.json',{'design':c['design'],'build_mode':mode,
              'cylinders':cylinder_records,'timing':timing_record,'known_incomplete':
              (['crank and rod train','cam and tappets'] if mode!='engine' else ['full mechanism visual/clearance validation'])+
              ['accessories','intake/exhaust/ignition routing','mount','finishing and integration']})
    path=out/('Warbird-'+mode+'.blend')
    bpy.ops.wm.save_as_mainfile(filepath=str(path))
    progress('saved',source=str(path),parts=len(g.PARTS))
    return {**summary,'source':str(path)}


def camera(name,position,target,lens=60,ortho=None):
    data=bpy.data.cameras.new(name);obj=bpy.data.objects.new(name,data)
    g.collection('Review studio').objects.link(obj)
    obj.location=position;obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()
    data.lens=lens;data.clip_start=.005;data.clip_end=100
    if ortho:data.type='ORTHO';data.ortho_scale=ortho
    return obj


def build_magneto(output):
    """Dedicated accessory candidate; call only after inspecting native ownership."""
    c=load_config();mc=magneto.load_config();out=Path(output);out.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.read_homefile(use_empty=True,use_factory_startup=True)
    bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=1
    g.reset_registry();g.make_materials({**c['finish'],**mc['finish']})
    g.assembly('powerplant','Accessory construction stand')
    record=magneto.build()
    summary=g.export_manifest(out/'magneto-manifest.json',{'design':mc['design'],'magneto':record})
    path=out/'Warbird-magneto.blend';bpy.ops.wm.save_as_mainfile(filepath=str(path))
    return {**summary,'source':str(path)}


def build_accessory(output):
    """Standalone rear-drive candidate; native ownership must be inspected first."""
    c=load_config();out=Path(output);out.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.read_homefile(use_empty=True,use_factory_startup=True)
    bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=1
    g.reset_registry();g.make_materials(c['finish'])
    g.assembly('powerplant','Rear accessory construction stand')
    record=accessory.build()
    summary=g.export_manifest(out/'accessory-manifest.json',{'accessory':record})
    path=out/'Warbird-accessory.blend';bpy.ops.wm.save_as_mainfile(filepath=str(path))
    return {**summary,'source':str(path)}


def build_generator(output):
    """Standalone generator; preserve accepted sources in earlier directories."""
    c=load_config();gc=generator.load_config();out=Path(output);out.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.read_homefile(use_empty=True,use_factory_startup=True)
    bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=1
    g.reset_registry();g.make_materials({**c['finish'],**gc['finish']})
    g.assembly('powerplant','Generator construction stand')
    record=generator.build()
    summary=g.export_manifest(out/'generator-manifest.json',{'generator':record})
    path=out/'Warbird-generator.blend';bpy.ops.wm.save_as_mainfile(filepath=str(path))
    return {**summary,'source':str(path)}


def build_oil_pump(output):
    """Dedicated pump candidate after native ownership and scene inspection."""
    c=load_config();out=Path(output);out.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.read_homefile(use_empty=True,use_factory_startup=True)
    bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=1
    g.reset_registry();g.make_materials(c['finish'])
    g.assembly('powerplant','Lubrication construction stand')
    record=oil_pump.build()
    summary=g.export_manifest(out/'oil-pump-manifest.json',{'oil_pump':record})
    path=out/'Warbird-oil-pump.blend';bpy.ops.wm.save_as_mainfile(filepath=str(path))
    return {**summary,'source':str(path)}


def render(output,view='cylinder_assembled'):
    c=load_config();sc=bpy.context.scene
    studio=g.collection('Review studio')
    for obj in list(studio.objects):bpy.data.objects.remove(obj,do_unlink=True)
    sc.render.engine='CYCLES';sc.cycles.samples=c['studio']['samples'];sc.cycles.use_denoising=True
    sc.render.resolution_x=c['studio']['resolution'][0];sc.render.resolution_y=c['studio']['resolution'][1]
    sc.render.resolution_percentage=100
    sc.world=bpy.data.worlds.new('WB_review_world');sc.world.use_nodes=True
    sc.world.node_tree.nodes['Background'].inputs['Color'].default_value=(*c['studio']['background'],1)
    sc.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.6
    sc.view_settings.view_transform='AgX'
    full_engine=view.startswith('engine_')
    accessory=view.startswith('magneto_')
    gearbox=view.startswith('accessory_')
    electrical=view.startswith('generator_')
    lubrication=view.startswith('oil_pump_')
    head_fit=view.startswith('head_fit_')
    # Small accessory studies need less fill than the larger engine studio.
    # The original rig washed black enamel and bare alloy into similar whites.
    if gearbox or electrical or lubrication or head_fit:
        sc.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.35
    target=(.020,0,.045) if lubrication else ((0,0,.135) if electrical else ((0,0,.085) if gearbox else ((0,.030,.09) if accessory else ((0,0,0) if full_engine else (0,0,.46)))))
    for name,pos,energy,size in [('Key',(1,-1,2),c['studio']['key_energy'],1.3),('Fill',(-.5,-1,.9),c['studio']['fill_energy'],1),('Rim',(-.7,1,1.6),c['studio']['rim_energy'],.9)]:
        if full_engine:pos=tuple(v*1.8 for v in pos);energy*=3.5;size*=1.5
        if gearbox or electrical or lubrication or head_fit:energy*=.18
        data=bpy.data.lights.new(name,'AREA');data.energy=energy;data.shape='DISK';data.size=size
        obj=bpy.data.objects.new(name,data);studio.objects.link(obj);obj.location=pos
        obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()
    floor=g.box('_studio_floor',(200,200,.05),matrix=Matrix.Translation((0,0,-.100 if accessory else (-.80 if full_engine else -.20))))
    for coll in list(floor.users_collection):coll.objects.unlink(floor)
    studio.objects.link(floor)
    floor_mat=bpy.data.materials.new('WB_review_floor');floor_mat.use_nodes=True
    floor_mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.036,.044,.052,1)
    floor_mat.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.68
    floor.data.materials.append(floor_mat)
    hidden=[];original_matrices={};temporary_objects=[]
    try:
        parts=[o for o in bpy.data.objects if o.get('part_id')]
        if head_fit:
            prefix='powerplant.cylinder.01.'
            keep={'head','intake.valve','intake.seat','intake.guide','exhaust.valve','exhaust.seat','exhaust.guide',
                  'spark_plug.1','spark_plug.2','spark_plug_bushing.1','spark_plug_bushing.2',
                  'spark_plug_gasket.1','spark_plug_gasket.2'}
            for o in parts:
                pid=o['part_id']
                if not pid.startswith(prefix) or pid[len(prefix):] not in keep:
                    hidden.append(o);o.hide_render=True
            if view=='head_fit_section':
                source=bpy.data.objects[prefix+'head'];hidden.append(source);source.hide_render=True
                section=source.copy();section.data=source.data.copy();section.name='Review head section'
                del section['part_id'];studio.objects.link(section);section.hide_render=False
                for mod in list(section.modifiers):section.modifiers.remove(mod)
                g.boolean(section,g.box('_section_half',(1,1,1),matrix=g.frame((-.5,0,.55))))
                g.finish(section,0);temporary_objects.append(section)
                sc.camera=camera('Review camera',(-.65,-.40,.42),(0,0,.535),ortho=.31)
            elif view=='head_fit_plugs_exploded':
                for o in parts:
                    pid=o['part_id']
                    if not pid.startswith(prefix):continue
                    tag=pid[len(prefix):]
                    if tag.startswith('spark_plug'):
                        offset=.055 if tag.startswith('spark_plug.') else (.029 if tag.startswith('spark_plug_gasket.') else .013)
                        original_matrices[o.name]=o.matrix_world.copy()
                        o.matrix_world.translation+=o.matrix_world.to_3x3().col[2]*offset
                sc.camera=camera('Review camera',(-.60,-.45,.78),(0,0,.55),ortho=.38)
            else:
                sc.camera=camera('Review camera',(-.60,-.45,.78),(0,0,.55),ortho=.31)
        elif lubrication:
            if view=='oil_pump_relief_exploded':
                for o in parts:
                    pid=o['part_id']
                    if '.relief.' not in pid:hidden.append(o);o.hide_render=True;continue
                    original_matrices[o.name]=o.matrix_world.copy()
                    tag=pid.rsplit('.',1)[-1]
                    offset={'ball':-.012,'cup':-.024,'spring':-.036,'cap':-.048,'cap_washer':-.048}.get(tag,0)
                    o.matrix_world.translation+=Vector((offset,0,0))
            elif view=='oil_pump_internals':
                for o in parts:
                    pid=o['part_id']
                    if any(k in pid for k in ('.plate.','.body.','.gasket.','.cover_bolt.','.cover_washer.')):
                        hidden.append(o);o.hide_render=True
            elif view=='oil_pump_exploded':
                for o in parts:
                    pid=o['part_id'];original_matrices[o.name]=o.matrix_world.copy()
                    offset=0
                    if any(k in pid for k in ('.scavenge.','.body.scavenge')) or pid.endswith('.gasket.3'):offset=.11
                    if pid.endswith(('.plate.separator','.bearing.separator','.gasket.2')):offset=.065
                    if any(k in pid for k in ('.plate.rear','.bearing.rear','.cover_bolt.','.cover_washer.')) or pid.endswith(('.gasket.4','.clip','.washer')) and '.port.' not in pid:offset=.20
                    o.matrix_world.translation+=Vector((0,0,offset))
            if view=='oil_pump_relief_exploded':
                sc.camera=camera('Review camera',(-.19,.23,.18),(-.050,.036,.0494),ortho=.16)
            else:
                sc.camera=camera('Review camera',(.42,-.52,.42),(.020,0,.15) if view=='oil_pump_exploded' else target,
                                 ortho=.52 if view=='oil_pump_exploded' else .28)
        elif electrical:
            if view in ('generator_internals','generator_armature'):
                for o in parts:
                    pid=o['part_id']
                    hide=pid.endswith(('.field_frame','.end.front','.end.rear','.brush_band')) or '.tie_rod.' in pid or '.field.' in pid and '.screw.' in pid
                    if view=='generator_armature':hide=not any(k in pid for k in ('.armature.','.commutator.')) and not pid.endswith('.shaft')
                    if hide:hidden.append(o);o.hide_render=True
            sc.camera=camera('Review camera',(.48,-.60,.40),target,ortho=.46)
        elif gearbox:
            if view=='accessory_gears':
                for o in parts:
                    pid=o['part_id']
                    if pid.endswith(('.cover','.cover_gasket','.transit_cover','.gasket','.bearing.rear')) or '.cover_bolt.' in pid or '.cover_washer.' in pid or '.blank_bolt.' in pid or '.blank_washer.' in pid:
                        hidden.append(o);o.hide_render=True
            elif view=='accessory_exploded':
                for o in parts:
                    pid=o['part_id'];original_matrices[o.name]=o.matrix_world.copy()
                    offset=.26 if pid.endswith(('.cover','.cover_gasket','.bearing.rear')) or '.cover_bolt.' in pid or '.cover_washer.' in pid else 0
                    if pid.endswith(('.transit_cover','.gasket')) or '.blank_bolt.' in pid or '.blank_washer.' in pid:offset=.42
                    o.matrix_world.translation+=Vector((0,0,offset))
            elif view=='accessory_oil_detached':
                for o in parts:
                    if o['part_id'].startswith('powerplant.lubrication.oil_pump.'):
                        original_matrices[o.name]=o.matrix_world.copy()
                        o.matrix_world.translation+=Vector((0,0,.10))
            elif view in ('accessory_generator_detached','accessory_generator_bolts'):
                for o in parts:
                    pid=o['part_id']
                    if pid.startswith('powerplant.electrical.generator.'):
                        if view.endswith('_bolts') and '.mount_bolt.' not in pid and '.mount_washer.' not in pid:continue
                        original_matrices[o.name]=o.matrix_world.copy()
                        offset=.30 if view.endswith('_bolts') or '.mount_bolt.' in pid else .12
                        o.matrix_world.translation+=Vector((0,0,offset))
            if view.startswith('accessory_generator_'):
                sc.camera=camera('Review camera',(.80,.98,1.05),(0,0,.25),ortho=1.0)
            elif view.startswith('accessory_oil_'):
                sc.camera=camera('Review camera',(-.70,.92,.96),(0,0,.20),ortho=.90)
            else:
                sc.camera=camera('Review camera',(.70,-.92,.96),(0,0,.29) if view=='accessory_exploded' else target,
                                 ortho=1.20 if view=='accessory_exploded' else .77)
        elif accessory:
            if view=='magneto_impulse_exploded':
                for o in parts:
                    pid=o['part_id']
                    if '.impulse.' not in pid:hidden.append(o);o.hide_render=True;continue
                    original_matrices[o.name]=o.matrix_world.copy()
                    if pid.endswith('.body'):o.matrix_world.translation+=Vector((-.080,0,0))
                    elif not pid.endswith('.spring') and '.stop_pin.' not in pid:
                        o.matrix_world.translation+=Vector((0,0,.050))
                sc.camera=camera('Review camera',(.22,-.30,.25),(-.025,0,0),ortho=.26)
            elif view=='magneto_internals':
                for o in parts:
                    pid=o['part_id']
                    if any(pid.endswith('.'+suffix) for suffix in ('housing','gear_cover','distributor.cap','breaker.cover','coil.wrap')):
                        hidden.append(o);o.hide_render=True
            if view!='magneto_impulse_exploded':
                sc.camera=camera('Review camera',(.32,-.38,.32),target,ortho=.36)
        elif view.startswith('engine_rear_'):
            if view in ('engine_rear_intake_connection','engine_rear_intake_exploded'):
                for o in parts:
                    pid=o['part_id']
                    if not pid.startswith(('powerplant.induction.cylinder.01.','powerplant.cylinder.01.')) and pid!='powerplant.rear_joint.housing':
                        hidden.append(o);o.hide_render=True;continue
                    if view.endswith('_exploded'):
                        offset=Vector((0,0,0))
                        if pid=='powerplant.induction.cylinder.01.elbow':offset=Vector((-.10,0,0))
                        elif pid=='powerplant.induction.cylinder.01.head_gasket':offset=Vector((-.04,0,0))
                        elif pid.startswith('powerplant.induction.cylinder.01.head_'):offset=Vector((-.16,0,0))
                        elif pid.startswith('powerplant.induction.cylinder.01.clamp'):offset=Vector((0,-.11,0))
                        elif pid=='powerplant.induction.cylinder.01.boot':offset=Vector((-.13,-.05,0))
                        elif pid.startswith('powerplant.induction.cylinder.01.') and pid.rsplit('.',1)[-1] in ('riser','gland_nut','packing','follower'):offset=Vector((0,0,.07))
                        if offset.length:
                            original_matrices[o.name]=o.matrix_world.copy();o.matrix_world.translation+=offset
                sc.camera=camera('Review camera',(-1.4,-1.4,.85),(-.15,0,.35),ortho=1.0)
            elif view in ('engine_rear_magnetos','engine_rear_magnetos_detached'):
                for o in parts:
                    pid=o['part_id']
                    if not pid.startswith(('powerplant.accessory.','powerplant.electrical.generator.',
                                           'powerplant.lubrication.oil_pump.','powerplant.ignition.magneto.')):
                        hidden.append(o);o.hide_render=True;continue
                    if view.endswith('_detached') and pid.startswith('powerplant.ignition.magneto.') and '.mount.' not in pid:
                        original_matrices[o.name]=o.matrix_world.copy()
                        offset=.25 if '.mount_bolt.' in pid else .12
                        o.matrix_world.translation+=Vector((-offset,0,0))
                sc.camera=camera('Review camera',(-1.6,-1.3,.95),(-.55,0,0),ortho=.9)
            elif view=='engine_rear_joint_exploded':
                for o in parts:
                    pid=o['part_id']
                    if not pid.startswith('powerplant.rear_joint.') and pid not in (
                            'powerplant.crankcase.rear','powerplant.accessory.housing',
                            'powerplant.accessory.input.sleeve','powerplant.rotating.crank.rear'):
                        hidden.append(o);o.hide_render=True;continue
                    offset=0
                    if pid.startswith('powerplant.accessory.'):offset=.30
                    elif pid in ('powerplant.rear_joint.cover','powerplant.rear_joint.outer_gasket',
                                  'powerplant.rear_joint.inner_gasket','powerplant.rear_joint.accessory_gasket'):
                        offset=.14
                    elif '.cover_bolt.' in pid or '.cover_washer.' in pid:offset=.20
                    elif '.accessory_' in pid:offset=.14
                    if offset:
                        original_matrices[o.name]=o.matrix_world.copy()
                        o.matrix_world.translation+=Vector((-offset,0,0))
                sc.camera=camera('Review camera',(-1.5,-1.5,1.0),(-.35,0,0),ortho=1.3)
            elif view=='engine_rear_drive':
                keep={'powerplant.rear_joint.coupling','powerplant.rear_joint.key.crank',
                      'powerplant.rear_joint.key.accessory','powerplant.rear_joint.seal.front',
                      'powerplant.rear_joint.seal.rear','powerplant.rotating.crank.rear',
                      'powerplant.accessory.input.sleeve','powerplant.crankcase.bearing.rear'}
                for o in parts:
                    pid=o['part_id']
                    if pid not in keep:hidden.append(o);o.hide_render=True;continue
                    if pid=='powerplant.rear_joint.coupling':
                        original_matrices[o.name]=o.matrix_world.copy()
                        o.matrix_world.translation+=Vector((0,0,.12))
                sc.camera=camera('Review camera',(-.8,-1.1,.6),(-.2,0,0),ortho=.65)
            else:
                sc.camera=camera('Review camera',(-2.6,-2.8,1.4),(-.18,0,0),ortho=1.95)
            # Fit the visible review geometry, including separated service pieces.
            bpy.context.view_layer.update();cam=sc.camera;q=cam.rotation_euler.to_quaternion()
            points=[q.inverted()@(o.matrix_world@Vector(corner)-cam.location)
                    for o in parts if not o.hide_render for corner in o.bound_box]
            lo=[min(p[i] for p in points) for i in range(2)];hi=[max(p[i] for p in points) for i in range(2)]
            aspect=sc.render.resolution_x/sc.render.resolution_y
            cam.data.ortho_scale=max(hi[0]-lo[0],(hi[1]-lo[1])*aspect)*1.16
            cam.location+=q@Vector(((lo[0]+hi[0])/2,(lo[1]+hi[1])/2,0))
        elif view=='engine_rotating':
            for o in parts:
                pid=o['part_id']
                keep=pid.startswith('powerplant.rotating.') or '.piston' in pid or '.pin_plug.' in pid
                if not keep:hidden.append(o);o.hide_render=True
            sc.camera=camera('Review camera',(2.8,-.5,.55),(0,0,0),ortho=1.2)
        elif view.startswith('engine_timing'):
            for o in parts:
                if not o['part_id'].startswith('powerplant.timing.'):
                    hidden.append(o);o.hide_render=True
            sc.camera=camera('Review camera',(-2.1,-.8,.65) if view.endswith('_rear') else (2.1,-.8,.65),(.10,0,0),ortho=.66)
        elif view=='engine_front':
            sc.camera=camera('Review camera',(3.5,-.02,.1),(0,0,0),ortho=1.5)
        elif view=='cylinder_assembled':
            sc.camera=camera('Review camera',(.85,-.93,.86),target,ortho=.60)
        elif view=='cylinder_internals':
            for o in parts:
                pid=o['part_id']
                if any(pid.endswith(x) for x in ('.barrel','.head','.cover','.cover_gasket','.pushrod_tube')) or '.base_' in pid or '.cover_screw.' in pid:
                    hidden.append(o);o.hide_render=True
            sc.camera=camera('Review camera',(.78,-.9,.80),target,ortho=.54)
        elif view=='cylinder_exploded':
            for o in parts:
                pid=o['part_id'];original_matrices[o.name]=o.matrix_world.copy()
                offset=Vector((0,0,0))
                if pid.endswith('.barrel'):offset=Vector((0,.30,0))
                elif pid.endswith('.head'):offset=Vector((0,-.30,.11))
                elif pid.endswith('.cover') or '.cover_screw.' in pid or pid.endswith('.cover_gasket'):offset=Vector((0,0,.22))
                elif '.piston_ring.' in pid:offset=Vector((.22,0,0))
                o.matrix_world.translation+=offset
            sc.camera=camera('Review camera',(1.1,-1.4,1.2),(0,0,.54),ortho=1.05)
        else:
            sc.camera=camera('Review camera',(2.6,-2.8,1.4),(0,0,0),ortho=1.65)
        sc.render.filepath=str(Path(output)/f'{view}.png')
        bpy.ops.render.render(write_still=True)
        return {'view':view,'path':sc.render.filepath}
    finally:
        for o in hidden:o.hide_render=False
        for name,matrix in original_matrices.items():bpy.data.objects[name].matrix_world=matrix
        for obj in temporary_objects:
            mesh=obj.data;bpy.data.objects.remove(obj,do_unlink=True)
            if mesh.users==0:bpy.data.meshes.remove(mesh)


def inspect():
    parts=[o for o in bpy.data.objects if o.get('part_id')]
    return {'file':bpy.data.filepath,'dirty':bpy.data.is_dirty,'parts':len(parts),
            'assemblies':len([o for o in bpy.data.objects if o.type=='EMPTY' and o.get('assembly_id')]),
            'triangles_raw':sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in parts),
            'names':[o.name for o in parts[:12]]}
