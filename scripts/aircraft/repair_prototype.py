"""Quick serviceable engine for the first playable repair, authored via Blender MCP.

Centimetres, +X nose, +Y port in Blender. Existing red-aircraft datum is retained.
Source engine components stay separate; only the non-interactive display group is
combined for the inexpensive first playtest. Four handled pieces remain distinct.
"""
import json,math
from pathlib import Path
import bpy
from mathutils import Matrix,Vector
from warbird import geometry as g

FINISH={
 'red':dict(color=[.28,.012,.007],metallic=.25,roughness=.43,grain=1,bump=0),
 'alloy':dict(color=[.28,.30,.31],metallic=.85,roughness=.4,grain=1,bump=0),
 'steel':dict(color=[.075,.085,.095],metallic=.9,roughness=.35,grain=1,bump=0),
 'rubber':dict(color=[.012,.016,.014],metallic=0,roughness=.72,grain=1,bump=0),
 'ceramic':dict(color=[.74,.71,.61],metallic=0,roughness=.32,grain=1,bump=0),
 'fouled':dict(color=[.052,.044,.030],metallic=.1,roughness=.83,grain=1,bump=0),
 'brass':dict(color=[.34,.21,.06],metallic=.8,roughness=.35,grain=1,bump=0),
 'green':dict(color=[.06,.22,.09],metallic=.15,roughness=.5,grain=1,bump=0),
}

def author(output):
    out=Path(output);out.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.read_homefile(use_empty=True,use_factory_startup=True)
    bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=.01
    g.reset_registry();g.make_materials(FINISH);groups={};parts=[]
    def keep(obj,name,group,bevel=.08):
        obj.name=name
        obj['service_id']='repair.'+name.lower();obj['prototype_role']=group
        if bevel:g.finish(obj,bevel)
        groups.setdefault(group,[]).append(obj);parts.append(obj);return obj
    def cyl(name,p,r,l,axis=(1,0,0),mat='alloy',group='EngineCore',inner=0,segments=32):
        return keep(g.cylinder(name,r,l,mat,g.frame(p,axis),inner=inner,segments=segments),name,group)
    engine=Vector((335,0,8))
    cyl('SplitCrankcase',engine,21,29,mat='alloy',segments=64)
    cyl('CrankcaseFrontCover',engine+Vector((15,0,0)),19,3,mat='steel',segments=48)
    cyl('PropellerShaft',(368,0,8),5,28,mat='steel')
    for i in range(9):
        a=math.tau*i/9;direction=Vector((0,math.sin(a),math.cos(a)))
        p=engine+direction*31
        cyl(f'Cylinder{i+1:02d}_Barrel',p,7.6,22,direction,'steel',segments=32)
        for fin in range(8):
            cyl(f'Cylinder{i+1:02d}_Fin{fin+1}',engine+direction*(23+fin*2.35),9.0,.65,direction,'alloy',segments=32)
        head=cyl(f'Cylinder{i+1:02d}_Head',engine+direction*45,10.3,7,direction,'alloy',segments=32)
        if i==2:
            for mod in list(head.modifiers):head.modifiers.remove(mod)
            g.drill(head,(344,46,16),(1,0,0),1.05,12);g.finish(head,.08)
        for sign in (-1,1):
            start=engine+direction*21+Vector((12,sign*3,0));end=engine+direction*43+Vector((9,sign*3,0))
            keep(g.sweep('_pushrod',[start,end],.7,'steel',sides=10),f'Cylinder{i+1:02d}_Pushrod{sign}','EngineCore')
        cyl(f'Cylinder{i+1:02d}_RockerCover',engine+direction*49,7.2,3.5,direction,'steel',segments=24)
    cyl('RearAccessoryCase',(306,0,8),18,14,mat='alloy',segments=48)
    cyl('MagnetoHousing',(306,26,10),7,17,mat='steel')
    cyl('StarterHousing',(306,-24,0),6,19,mat='steel')
    cyl('OilFilter',(310,8,-20),5,12,(0,0,1),'alloy')
    for side in (-1,1):
        keep(g.sweep('_engine_mount',[(289,side*32,-24),(307,side*22,4),(311,side*27,29)],2.2,'steel',sides=12),
             f'MountTube{side}','EngineCore')
    # 130-degree port-side panel and the complementary fixed cowling.
    frame=g.frame(engine,(1,0,0),(0,1,0))
    profile=[(-20,54),(-16,58),(31,58),(42,50),(42,49.3),(31,57.3),(-16,57.3),(-20,53.3)]
    panel=keep(g.lathe('_cowling',profile,'red',frame,52,angle=math.radians(129.5),phase=math.radians(-54.75)),
               'CowlingPanel','Cowling',.15)
    keep(g.lathe('_fixed_cowl',profile,'red',frame,88,angle=math.radians(229.5),phase=math.radians(75.25)),
         'FixedCowling','FixedCowling',.15)
    keep(g.box('_panel_handle',(13,2.5,3),'steel',Matrix.Translation((343,60,8))),
         'CowlingHandle','Cowling',.4)
    for name,x in [('LatchA',320),('LatchB',366)]:
        keep(g.box('_latch',(8,2,3),'brass',Matrix.Translation((x,39,-36))),name,name,.35)
    # Plug cartridge: threads, hex, ceramic and terminal are visible material regions.
    plug=Vector((349,46,16))
    for kind in ('OldPlug','NewPlug'):
        dirty=kind=='OldPlug';mat='fouled' if dirty else 'ceramic'
        cyl(kind+'_Thread',plug+Vector((-2.5,0,0)),.95,2,(1,0,0),'steel',kind,segments=24)
        cyl(kind+'_Hex',plug+Vector((-.8,0,0)),1.5,1.5,(1,0,0),'steel',kind,segments=6)
        cyl(kind+'_Insulator',plug+Vector((1.3,0,0)),.85,2.8,(1,0,0),mat,kind,segments=24)
        for n in range(4):cyl(kind+f'_Rib{n}',plug+Vector((.6+n*.5,0,0)),1,.20,(1,0,0),mat,kind,segments=24)
        cyl(kind+'_Terminal',plug+Vector((3.2,0,0)),.48,1.2,(1,0,0),'brass',kind,segments=20)
        if not dirty:cyl(kind+'_MakerBand',plug+Vector((.15,0,0)),.87,.35,(1,0,0),'green',kind,segments=24)
    leadpoints=[(357,46,16),(363,45,16),(367,39,20),(367,29,32),(358,21,42),(330,19,42),(310,24,30),(306,26,19)]
    keep(g.sweep('_lead',leadpoints,.8,'rubber',sides=12),'IgnitionCable','IgnitionLead',0)
    cyl('PlugBoot',(355.7,46,16),1.65,4.8,(1,0,0),'rubber','IgnitionLead',inner=.7,segments=24)
    cyl('MagnetoLeadFerrule',(306,26,19),1.4,3,(0,0,1),'brass','IgnitionLead',segments=20)
    pivots={'EngineCore':list(engine),'FixedCowling':list(engine),'Cowling':[343,58,8],
            'LatchA':[320,39,-36],'LatchB':[366,39,-36],
            'OldPlug':list(plug),'NewPlug':list(plug),'IgnitionLead':[355.7,46,16]}
    for obj in parts:
        fallback=next((m for m in obj.data.materials if m),g.MATERIALS['alloy'])
        for i,m in enumerate(obj.data.materials):
            if m is None:obj.data.materials[i]=fallback
    # Save full independent construction before creating disposable export groups.
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'RepairPrototype.blend'))
    rows=[]
    for group,objects in groups.items():
        bpy.ops.object.select_all(action='DESELECT');copies=[]
        for obj in objects:
            duplicate=obj.copy();duplicate.data=obj.data.copy();bpy.context.collection.objects.link(duplicate)
            duplicate.select_set(True);copies.append(duplicate)
        bpy.context.view_layer.objects.active=copies[0]
        bpy.ops.object.convert(target='MESH');bpy.ops.object.join();merged=bpy.context.object
        # Bake world coordinates, then centre the exported mesh on its grip pivot.
        world=merged.matrix_world.copy();origin=Vector(pivots[group])
        for v in merged.data.vertices:v.co=world@v.co-origin
        merged.matrix_world=Matrix.Identity(4);merged.name='SM_Repair_'+group
        bpy.context.view_layer.update();merged.data.calc_loop_triangles()
        filename=merged.name+'.fbx'
        bpy.ops.export_scene.fbx(filepath=str(out/filename),use_selection=True,object_types={'MESH'},
            apply_unit_scale=True,global_scale=1,apply_scale_options='FBX_SCALE_UNITS',
            axis_forward='-Y',axis_up='Z',use_space_transform=True,bake_space_transform=False,
            mesh_smooth_type='OFF',use_mesh_modifiers=True,add_leaf_bones=False)
        rows.append({'part':group,'asset':merged.name,'file':filename,'pivot_blender_cm':list(origin),
             'pivot_unreal_cm':[origin.x,-origin.y,origin.z],'triangles':len(merged.data.loop_triangles),
             'materials':[m.name.removeprefix('WB_') for m in merged.data.materials]})
        bpy.data.objects.remove(merged,do_unlink=True)
    manifest={'units':'centimetres','stage':'rough repair playtest','parts':rows,
          'source_objects':len(parts),'source_components':[o.name for o in parts],
          'handled_parts':['Cowling','IgnitionLead','OldPlug','NewPlug'],
          'limits':['rough forms and simple materials','only selected repair parts interactive','snap seating, no wrench or thread simulation']}
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    return manifest


def render(output):
    sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=16
    sc.cycles.use_denoising=True;sc.render.resolution_x=1200;sc.render.resolution_y=900;sc.render.resolution_percentage=100
    sc.world=bpy.data.worlds.new('Repair review');sc.world.use_nodes=True
    sc.world.node_tree.nodes['Background'].inputs['Color'].default_value=(.24,.28,.32,1)
    sc.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.7;sc.view_settings.view_transform='AgX'
    for name,p,power,size in [('Key',(500,240,320),1500000,250),('Fill',(300,-230,180),1000000,210)]:
        data=bpy.data.lights.new(name,'AREA');data.energy=power;data.shape='DISK';data.size=size
        obj=bpy.data.objects.new(name,data);sc.collection.objects.link(obj);obj.location=p
        obj.rotation_euler=(Vector((335,0,8))-obj.location).to_track_quat('-Z','Y').to_euler()
    data=bpy.data.cameras.new('RepairCamera');cam=bpy.data.objects.new('RepairCamera',data);sc.collection.objects.link(cam)
    cam.location=(565,290,135);cam.rotation_euler=(Vector((333,0,8))-cam.location).to_track_quat('-Z','Y').to_euler()
    data.type='ORTHO';data.ortho_scale=185;data.clip_start=1;data.clip_end=2000;sc.camera=cam
    hidden=[]
    for obj in bpy.data.objects:
        if obj.get('prototype_role')=='NewPlug':hidden.append(obj);obj.hide_render=True
    results=[]
    for view in ('assembled','open'):
        if view=='open':
            for obj in bpy.data.objects:
                if obj.get('prototype_role') in ('Cowling','LatchA','LatchB'):hidden.append(obj);obj.hide_render=True
        sc.render.filepath=str(Path(output)/('source-'+view+'.png'));bpy.ops.render.render(write_still=True);results.append(sc.render.filepath)
    for obj in hidden:obj.hide_render=False
    return results
