"""Mount the reviewed oil-pump construction on a fresh accessory-case candidate."""
import json
import math
from pathlib import Path
import bpy
from mathutils import Matrix
from . import geometry as g
from . import accessory,accessory_layout,oil_pump,oil_pump_layout


def build(output):
    out=Path(output);out.mkdir(parents=True,exist_ok=True)
    c=json.loads(Path(__file__).with_name('engine.json').read_text(encoding='utf-8'))
    a=accessory_layout.load_config();layout=accessory_layout.audit(a)
    port=next(p for p in layout['ports'] if p['id']=='oil_pump')
    bpy.ops.wm.read_homefile(use_empty=True,use_factory_startup=True)
    bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=1
    g.reset_registry();g.make_materials(c['finish']);g.assembly('powerplant','Accessory and oil-pump installation')
    accessory.build()
    old='powerplant.accessory.oil_pump.';aid='powerplant.lubrication.oil_pump'
    removed=[pid for pid in g.PARTS if pid==old+'transit_cover' or pid.startswith((old+'blank_bolt.',old+'blank_washer.'))]
    for pid in removed:
        obj=g.PARTS.pop(pid);bpy.data.objects.remove(obj,do_unlink=True)
    root=Matrix.Translation((port['x'],port['y'],a['mount_face_z']+a['port_gasket_thickness']))
    pump=oil_pump.build(root)
    pc=oil_pump_layout.load_config();mount_bolts=[]
    for i in range(4):
        angle=math.tau*i/4;x=pc['mount_bolt_circle']*math.cos(angle);y=pc['mount_bolt_circle']*math.sin(angle)
        bid=aid+f'.mount_bolt.{i+1}';mount_bolts.append(bid)
        g.fastener(bid,aid,root@g.frame((x,y,.006+.00084)),radius=.003,length=.016)
        g.fastener(aid+f'.mount_washer.{i+1}',aid,root@g.frame((x,y,.006+.00042)),radius=.003,
                   kind='washer',requires=(bid,))
    front=g.PARTS[aid+'.plate.front']
    front['remove_after']=json.dumps(json.loads(front['remove_after'])+mount_bolts)
    gasket=g.PARTS[old+'gasket'];gasket['remove_after']=json.dumps([aid+'.plate.front'])
    cover=g.PARTS['powerplant.accessory.cover']
    cover['remove_after']=json.dumps([aid+'.plate.front' if d==old+'transit_cover' else d for d in json.loads(cover['remove_after'])])
    assembly=g.ASSEMBLIES[aid]
    assembly['detach_as_assembly_after']=json.dumps(mount_bolts)
    assembly['detach_direction_in_parent']=[0.0,0.0,1.0]
    assembly['external_hose_disconnects']='Four oil unions are open; hoses not yet installed.'
    connectors=json.loads(g.PARTS[old+'shaft']['connectors'])
    for rec in connectors:rec['mate']=aid+'.input'
    g.PARTS[old+'shaft']['connectors']=json.dumps(connectors)
    pump['module_parts']=pump['part_count']
    pump['part_count']=len([pid for pid in g.PARTS if pid.startswith(aid+'.')])
    summary=g.export_manifest(out/'oil-pump-installation-manifest.json',{'oil_pump':pump,
         'replaced_transit_parts':removed,'mount_origin':list(root.translation),
         'assembly_mounts':[{'assembly':aid,'detach_after':mount_bolts,'direction_in_parent':[0,0,1],
                             'external_connections':'Four open oil unions; hose disconnect rules await installation.'}],
         'known_incomplete':['Other accessory pads retain transit covers.','Full engine, induction, oil lines, tank/filter/cooler, service sweeps and motion acceptance remain unfinished.']})
    path=out/'Warbird-accessory-oil-pump.blend';bpy.ops.wm.save_as_mainfile(filepath=str(path))
    return {**summary,'source':str(path)}
