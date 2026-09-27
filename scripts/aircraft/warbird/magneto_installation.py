"""Fit preserved magneto02 geometry to the integrated engine source.

Only the left unit keeps its reviewed impulse mechanism. The right variant uses
a shortened tang shaft and a separate direct coupling. Timing remains unvalidated.
"""
import hashlib
import json
import math
from pathlib import Path
import bpy
import bmesh
from mathutils import Matrix, Vector
from . import geometry as g
from . import accessory_layout, engine_integration

BASE=Path('D:/SeaplaneVR-Assets/aircraft/warbird-v001')
ENGINE=BASE/'engine-integration-02/Warbird-engine-accessories.blend'
MAGNETO=BASE/'magneto-review-02/Warbird-magneto.blend'
LEFT='powerplant.ignition.magneto.left'


def import_unit(side,root):
    aid='powerplant.ignition.magneto.'+side
    with bpy.data.libraries.load(str(MAGNETO),link=False) as (src,dst):
        dst.objects=[name for name in src.objects if name.startswith('powerplant')]
    loaded=[obj for obj in dst.objects if obj is not None]
    for obj in loaded:g.collection('Service parts' if obj.type=='MESH' else 'Service assemblies').objects.link(obj)
    bpy.context.view_layer.update()
    matrices={obj:obj.matrix_world.copy() for obj in loaded}
    stand=next(obj for obj in loaded if obj.type=='EMPTY' and obj.get('assembly_id')=='powerplant')
    for obj in loaded:
        if obj==stand:continue
        for prop in ('part_id','assembly_id','shared_geometry_template_id'):
            if obj.get(prop):obj[prop]=obj[prop].replace(LEFT,aid)
        for prop in ('remove_after','connectors'):
            if obj.get(prop):obj[prop]=obj[prop].replace(LEFT,aid)
        obj.name=obj.get('part_id',obj.get('assembly_id',obj.name))
        if obj.type=='MESH':obj.data=obj.data.copy()
        if obj.parent==stand:obj.parent=g.ASSEMBLIES['powerplant.accessory']
    def depth(obj):
        n=0
        while obj.parent:n+=1;obj=obj.parent
        return n
    for obj in sorted((o for o in loaded if o!=stand),key=depth):
        obj.matrix_world=root@matrices[obj];bpy.context.view_layer.update()
    retained=[obj for obj in loaded if obj!=stand]
    bpy.data.objects.remove(stand,do_unlink=True)
    for obj in retained:
        if obj.get('part_id'):obj['assembled_matrix']=[float(v) for row in obj.matrix_world for v in row]
    engine_integration.restore_registry()
    g.ASSEMBLIES[aid]['label']=side.title()+' nine-terminal magneto'
    return aid


def build(output):
    out=Path(output);out.mkdir(parents=True,exist_ok=True)
    sources={ENGINE:'566c341c2e58648fad99af7cf9573d55734b2c0af723b991f675d60cccf688b2',
             MAGNETO:'74a8f5abe3f37ec6cb658f66f4b0242c02b723b004f3b01cd4e2136595a7042b'}
    for path,digest in sources.items():
        if hashlib.sha256(path.read_bytes()).hexdigest()!=digest:raise ValueError('Reviewed source changed: '+str(path))
    bpy.ops.wm.open_mainfile(filepath=str(ENGINE))
    studio=bpy.data.collections.get('Review studio')
    if studio:
        for obj in list(studio.objects):bpy.data.objects.remove(obj,do_unlink=True)
    engine_integration.restore_registry()
    a=accessory_layout.load_config();ports=accessory_layout.layout(a)
    accessory=g.ASSEMBLIES['powerplant.accessory'];accessory_frame=accessory.matrix_world.copy()
    removed=[];records=[]
    def remove(pid):
        obj=g.PARTS.pop(pid);bpy.data.objects.remove(obj,do_unlink=True)
    def machine(obj):
        for mod in list(obj.modifiers):obj.modifiers.remove(mod)
    # The preserved casting has 0.15 mm of boss stock above its gasket faces.
    # Machine the candidate, preserving all previously reviewed source files.
    cover=g.PARTS['powerplant.accessory.cover'];machine(cover)
    g.boolean(cover,g.box('_face_accessory_mounts',(1,1,.040),
                         matrix=accessory_frame@g.frame((0,0,a['mount_face_z']+.020))))
    # Coplanar flange cuts can leave edge-only remnants with no solid faces.
    bm=bmesh.new();bm.from_mesh(cover.data)
    bmesh.ops.delete(bm,geom=[e for e in bm.edges if e.is_wire],context='EDGES')
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_edges],context='VERTS')
    bm.to_mesh(cover.data);bm.free();cover.data.update()
    g.finish(cover,.0006)
    for side in ('left','right'):
        port=next(p for p in ports if p['id']=='magneto_'+side)
        old='powerplant.accessory.magneto_'+side+'.'
        old_parts=[pid for pid in g.PARTS if pid==old+'transit_cover' or pid.startswith((old+'blank_bolt.',old+'blank_washer.'))]
        for pid in old_parts:remove(pid)
        removed.extend(old_parts)
        pad=accessory_frame@g.frame((port['x'],port['y'],a['mount_face_z']+a['port_gasket_thickness']))
        standoff=.0404 if side=='left' else 0
        root=pad@Matrix.Translation((0,0,standoff))
        aid=import_unit(side,root);mount_id=aid+'.mount'
        g.assembly(mount_id,side.title()+' magneto mounting and drive interface','powerplant.accessory',pad)
        def frame(p=(0,0,0),axis=(0,0,1)):return root@g.frame(p,axis)
        def register(obj,suffix,label,material='polished_steel',requires=(),bevel=.00015):
            g.register(obj,mount_id+'.'+suffix,mount_id,label,material,requires=requires,remove=(0,0,1))
            if bevel:g.finish(obj,bevel)
            return obj
        # Expose the mounting seats, keeping a flat six-millimetre flange.
        housing=g.PARTS[aid+'.housing'];machine(housing)
        g.boolean(housing,g.lathe('_flange_seat_relief',[(.006,.080),(.012,.080),(.012,.065),(.006,.065)],
                                 matrix=root,segments=128))
        mount_bolts=[]
        for i,sign in enumerate((1,-1),1):
            remove(aid+f'.mount_bolt.{i}');remove(aid+f'.mount_washer.{i}')
            bid=aid+f'.mount_bolt.{i}';mount_bolts.append(bid)
            g.fastener(bid,aid,frame((sign*.071,0,.00684)),radius=.003,length=.014)
            washer=g.cylinder('_narrow_flange_washer',.0055,.00084,'polished_steel',
                              frame((sign*.071,0,.00642)),inner=.00324,segments=64)
            g.register(washer,aid+f'.mount_washer.{i}',aid,'Narrow flange washer','polished_steel',requires=(bid,))
            g.finish(washer,.00006)
        if side=='right':
            impulse=[pid for pid in g.PARTS if pid.startswith(aid+'.impulse.')]
            for pid in impulse:remove(pid)
            impulse_root=g.ASSEMBLIES.pop(aid+'.impulse');bpy.data.objects.remove(impulse_root,do_unlink=True)
            for pid,obj in g.PARTS.items():
                if pid.startswith(aid+'.'):
                    obj['remove_after']=json.dumps([d for d in json.loads(obj['remove_after']) if d not in impulse])
            shaft=g.PARTS[aid+'.shaft'];machine(shaft)
            g.boolean(shaft,g.box('_shorten_direct_shaft',(.060,.060,.100),matrix=frame((0,0,-.074))))
            for sign in (-1,1):
                g.boolean(shaft,g.box('_direct_tang_flat',(.025,.008,.0162),matrix=frame((0,sign*.008,-.0161))))
                # This variant is manufactured without the impulse stop-pin bores.
                g.boolean(housing,g.cylinder('_solid_stop_pin_blank',.0021,.009,
                          matrix=frame((0,sign*.039,.0045)),segments=48),'UNION')
            g.finish(shaft,.00012)
            driver=g.cylinder('_direct_magneto_coupling',.019,.0368,'forged_steel',frame((0,0,(-.0451-.0083)/2)))
            for r,z0,z1,width in ((.01215,-.0453,-.0312,.0063),(.00715,-.0242,-.0081,.0083)):
                socket=g.cylinder('_blind_tang_socket',r,z1-z0,matrix=frame((0,0,(z0+z1)/2)),segments=96)
                g.boolean(socket,g.box('_tang_socket_flats',(.040,width,z1-z0+.002),
                                       matrix=frame((0,0,(z0+z1)/2))),'INTERSECT')
                g.boolean(driver,socket)
            register(driver,'drive_adapter','Direct double-tang magneto coupling','forged_steel',requires=(aid+'.housing',))
            gasket_target=aid+'.housing'
        else:
            spacer=g.lathe('_impulse_spacer',[(0,.078),(.006,.078),(.006,.051),(.032,.051),
                       (.032,.078),(.040,.078),(.040,.043),(0,.043)],'cast_alloy',pad,128)
            gasket=g.cylinder('_spacer_top_gasket',.0777,.0004,'gasket',pad@g.frame((0,0,.0402)),inner=.043,segments=96)
            lower_bolts=[]
            for i,sign in enumerate((1,-1),1):
                x=sign*.071
                g.drill(spacer,(x,0,.003),(0,0,1),.00324,.010,pad)
                g.drill(spacer,(x,0,.036),(0,0,1),.00267,.008,pad)
                g.drill(gasket,(x,0,.040),(0,0,1),.00324,.008,pad)
                bid=mount_id+f'.spacer_bolt.{i}';lower_bolts.append(bid)
                g.fastener(bid,mount_id,pad@g.frame((x,0,.00684)),radius=.003,length=.014)
                g.fastener(mount_id+f'.spacer_washer.{i}',mount_id,pad@g.frame((x,0,.00642)),
                           radius=.003,kind='washer',requires=(bid,))
            register(spacer,'spacer','Removable impulse-coupling spacer','cast_alloy',
                     requires=[aid+'.housing',*lower_bolts],bevel=.0004)
            register(gasket,'upper_gasket','Magneto spacer upper gasket','gasket',requires=(aid+'.housing',),bevel=0)
            # Back-to-back blind tang and two-dog sockets leave an axial torque web.
            driver=g.lathe('_impulse_input_adapter',[(-.0855,.020),(-.059,.020),(-.059,.034),
                           (-.0463,.034),(-.0463,0),(-.0855,0)],'forged_steel',root,128)
            socket=g.cylinder('_gearbox_tang_socket',.01215,.014,matrix=frame((0,0,(-.0857-.0717)/2)),segments=96)
            g.boolean(socket,g.box('_gearbox_tang_flats',(.040,.0063,.016),matrix=frame((0,0,-.0787))),'INTERSECT')
            g.boolean(driver,socket)
            g.drill(driver,(0,0,(-.0622-.0461)/2),(0,0,1),.01515,.0161,root)
            for sign in (-1,1):
                g.boolean(driver,g.box('_impulse_dog_socket',(.0083,.0083,.0051),matrix=frame((sign*.024,0,-.04865))))
            register(driver,'drive_adapter','Gearbox tang to impulse drive-dog adapter','forged_steel',requires=(aid+'.housing',))
            gasket_target=mount_id+'.spacer'
        g.finish(housing,.0006)
        g.PARTS[old+'gasket']['remove_after']=json.dumps([gasket_target])
        cover=g.PARTS['powerplant.accessory.cover']
        cover['remove_after']=json.dumps([gasket_target if d==old+'transit_cover' else d for d in json.loads(cover['remove_after'])])
        shaft=g.PARTS[old+'shaft'];connections=json.loads(shaft['connectors'])
        for connector in connections:connector['mate']=mount_id+'.drive_adapter.input'
        shaft['connectors']=json.dumps(connections)
        adapter=g.PARTS[mount_id+'.drive_adapter']
        adapter['connectors']=json.dumps([{'id':mount_id+'.drive_adapter.input','kind':'blind_tang_socket',
                                           'mate':old+'output','running_ratio_to_input':1.0},
                                          {'id':mount_id+'.drive_adapter.output','kind':'two_dog_socket' if side=='left' else 'blind_tang_socket',
                                           'mate':aid+('.impulse.body' if side=='left' else '.shaft')}])
        assembly=g.ASSEMBLIES[aid]
        assembly['detach_as_assembly_after']=json.dumps(mount_bolts)
        assembly['detach_direction_in_parent']=[0.0,0.0,1.0]
        assembly['external_disconnects']='Ignition harness and P-lead remain unconnected; disconnect rules await wiring.'
        assembly['timing_status']='Static construction pose; crank/distributor phase and impulse release remain unvalidated.'
        records.append({'assembly':aid,'mounting_assembly':mount_id,'mount_origin':list(root.translation),
                        'standoff_m':standoff,'impulse_coupling':side=='left','detach_after':mount_bolts,
                        'units':sum(pid.startswith(aid+'.') and not pid.startswith(mount_id+'.') for pid in g.PARTS)})
    summary=g.export_manifest(out/'magneto-installation-manifest.json',{
        'magnetos':records,'replaced_transit_parts':removed,
        'source_files':[{'path':str(p),'sha256':h} for p,h in sources.items()],
        'known_incomplete':['Crank/distributor timing and impulse motion are not validated.',
                            'Ignition harness, P-leads and magneto02 internal lead terminations are unfinished.',
                            'Induction, starter, fuel/oil/electrical/cooling installation and engine mounts remain unfinished.',
                            'Whole-aircraft source, final finish, UVs, LODs and Unreal integration remain incomplete.']})
    path=out/'Warbird-engine-magnetos.blend';bpy.ops.wm.save_as_mainfile(filepath=str(path))
    return {**summary,'source':str(path)}
