"""Mount the generator beside the oil pump on a fresh accessory candidate."""
import json
import math
from pathlib import Path
import bpy
from mathutils import Matrix
from . import geometry as g
from . import accessory_layout, generator, generator_layout, oil_pump_installation


def build(output):
    out=Path(output);out.mkdir(parents=True,exist_ok=True)
    layout=generator_layout.audit()
    if layout['status']!='PASS':raise ValueError(layout['failures'])
    # This resets only the dedicated, previously inspected asset scene.
    oil_pump_installation.build(out/'oil-base')
    a=accessory_layout.load_config();c=generator.load_config()
    port=next(p for p in accessory_layout.layout(a) if p['id']=='generator')
    aid='powerplant.electrical.generator';old='powerplant.accessory.generator.'
    removed=[pid for pid in g.PARTS if pid==old+'transit_cover' or
             pid.startswith((old+'blank_bolt.',old+'blank_washer.'))]
    for pid in removed:
        obj=g.PARTS.pop(pid);bpy.data.objects.remove(obj,do_unlink=True)
    root=Matrix.Translation((port['x'],port['y'],a['mount_face_z']+a['port_gasket_thickness']))
    g.make_materials(c['finish']);record=generator.build(root)
    mount_bolts=[];receivers=[]
    washer_t=c['mount_bolt_radius']*.28
    for i in range(c['mount_bolt_count']):
        angle=math.tau*i/c['mount_bolt_count']
        x=c['mount_bolt_circle']*math.cos(angle);y=c['mount_bolt_circle']*math.sin(angle)
        bid=aid+f'.mount_bolt.{i+1}';mount_bolts.append(bid)
        g.fastener(bid,aid,root@g.frame((x,y,c['flange_thickness']+washer_t)),
                   radius=c['mount_bolt_radius'],length=.014)
        g.fastener(aid+f'.mount_washer.{i+1}',aid,root@g.frame((x,y,c['flange_thickness']+washer_t/2)),
                   radius=c['mount_bolt_radius'],kind='washer',requires=(bid,))
        receivers.append({'id':old+f'mount.{i+1}','kind':'threaded_mount_hole',
                          'position_local':[port['x']+x,port['y']+y,a['mount_face_z']],
                          'axis_local':[0,0,1],'mate':aid+f'.mount.{i+1}'})
    front=g.PARTS[aid+'.end.front']
    front['remove_after']=json.dumps(json.loads(front['remove_after'])+mount_bolts)
    g.PARTS[old+'gasket']['remove_after']=json.dumps([aid+'.end.front'])
    cover=g.PARTS['powerplant.accessory.cover']
    cover['remove_after']=json.dumps([aid+'.end.front' if p==old+'transit_cover' else p
                                    for p in json.loads(cover['remove_after'])])
    cover['connectors']=json.dumps(json.loads(cover['connectors'])+receivers)
    shaft=g.PARTS[old+'shaft'];connectors=json.loads(shaft['connectors'])
    for rec in connectors:rec['mate']=aid+'.coupling.input'
    shaft['connectors']=json.dumps(connectors)
    assembly=g.ASSEMBLIES[aid]
    assembly['detach_as_assembly_after']=json.dumps(mount_bolts)
    assembly['detach_direction_in_parent']=[0.0,0.0,1.0]
    assembly['external_disconnects']='Output wiring and cooling duct are unfinished; no connected harness is represented.'
    record['module_parts']=record['part_count']
    record['part_count']=len([pid for pid in g.PARTS if pid.startswith(aid+'.')])
    base=json.loads((out/'oil-base/oil-pump-installation-manifest.json').read_text(encoding='utf-8'))
    mounts=base['assembly_mounts']+[{'assembly':aid,'detach_after':mount_bolts,
                                   'direction_in_parent':[0,0,1],
                                   'external_connections':assembly['external_disconnects']}]
    summary=g.export_manifest(out/'generator-installation-manifest.json',{
        'generator':record,'oil_pump':base['oil_pump'],
        'replaced_transit_parts':base['replaced_transit_parts']+removed,'assembly_mounts':mounts,
        'known_incomplete':['Magneto pads retain transit covers.','Generator electrical/cooling connections remain unfinished.',
                            'Main engine/induction/starter and oil-system plumbing remain unfinished.',
                            'Sampled source service checks do not prove continuous removal or tool/hand access.']})
    path=out/'Warbird-accessory-generator-oil-pump.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(path))
    return {**summary,'source':str(path)}
