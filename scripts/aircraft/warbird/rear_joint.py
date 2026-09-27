"""Rear support casing and keyed accessory drive in an integrated engine candidate.

Original estimated construction. The annular space reserves the unfinished
induction section; this is not a completed intake or rated drive design.
"""
import json
import math
from pathlib import Path
import bpy
from mathutils import Vector
from . import geometry as g


def build():
    aid='powerplant.rear_joint'
    root=g.frame((-.1605,0,0),(-1,0,0),(0,1,0))
    g.assembly(aid,'Rear support casing and accessory drive','powerplant',root)
    def frame(p=(0,0,0),axis=(0,0,1)):return root@g.frame(p,axis)
    def ring(name,r,z0,z1,inner=0,material='cast_alloy'):
        return g.cylinder(name,r,z1-z0,material,frame((0,0,(z0+z1)/2)),inner=inner)
    def part(obj,name,label,material='cast_alloy',requires=(),bevel=.0003,axis=(0,0,1)):
        g.register(obj,aid+'.'+name,aid,label,material,requires=requires,remove=axis)
        if bevel:g.finish(obj,bevel)
        return obj
    def machine(obj):
        for modifier in list(obj.modifiers):obj.modifiers.remove(modifier)
    def bore(obj,p,r,length):return g.drill(obj,p,(0,0,1),r,length,root)
    def append_requires(obj,ids):obj['remove_after']=json.dumps(json.loads(obj['remove_after'])+list(ids))
    # Two castings provide a real mechanical bridge between the reviewed cores.
    front=g.lathe('_rear_support_front',[(0,.108),(.008,.108),(.045,.245),(.100,.245),
                  (.100,.233),(.051,.233),(.022,.074),(.008,.074),(.008,.046),(0,.046)],
                  'cast_alloy',root,144)
    g.boolean(front,ring('_central_drive_tunnel',.058,.0078,.100,.046),'UNION')
    rear=g.lathe('_rear_support_cover',[(.1005,.245),(.112,.245),(.112,.230),
                 (.132,.112),(.139,.112),(.139,.046),(.1005,.046)],'cast_alloy',root,144)
    case=g.PARTS['powerplant.crankcase.rear'];machine(case)
    front_gasket=ring('_rear_support_crank_gasket',.1075,-.0005,0,.065,'gasket')
    front_bolts=[]
    for i in range(12):
        a=math.tau*i/12;x=.098*math.cos(a);y=.098*math.sin(a)
        # Integral dry service towers carry a socket through the reserved plenum.
        tower=g.cylinder('_mount_access_tower',.011,.099,'cast_alloy',frame((x,y,.0505)))
        g.boolean(front,tower,'UNION')
        bore(front,(x,y,.059),.0083,.100)
        bore(front,(x,y,.005),.00324,.026)
        bore(front_gasket,(x,y,0),.00324,.008)
        bore(case,(x,y,-.008),.00267,.016)
        bid=aid+f'.front_bolt.{i+1:02d}';front_bolts.append(bid)
        g.fastener(bid,aid,frame((x,y,.009+.00084)),radius=.003,length=.022)
        g.fastener(aid+f'.front_washer.{i+1:02d}',aid,frame((x,y,.009+.00042)),
                   radius=.003,kind='washer',requires=(bid,))
    g.finish(case,.0007)
    # Separate inner and outer gaskets seal the central drive tunnel and split.
    outer_gasket=ring('_rear_support_outer_gasket',.2447,.100,.1005,.2327,'gasket')
    inner_gasket=ring('_rear_support_inner_gasket',.0578,.100,.1005,.046,'gasket')
    cover_bolts=[]
    for i in range(18):
        a=math.tau*(i+.5)/18;x=.239*math.cos(a);y=.239*math.sin(a)
        bore(rear,(x,y,.106),.00324,.040)
        bore(outer_gasket,(x,y,.100),.00324,.008)
        bore(front,(x,y,.091),.00267,.020)
        bid=aid+f'.cover_bolt.{i+1:02d}';cover_bolts.append(bid)
        g.fastener(bid,aid,frame((x,y,.11284)),radius=.003,length=.027)
        g.fastener(aid+f'.cover_washer.{i+1:02d}',aid,frame((x,y,.11242)),
                   radius=.003,kind='washer',requires=(bid,))
    # Accessory flange has a shallow relieved neck for removing mounting nuts.
    # The thread itself is represented by nominal receiving bores, not helical faces.
    accessory_root=g.ASSEMBLIES['powerplant.accessory'].matrix_world.copy()
    housing=g.PARTS['powerplant.accessory.housing'];machine(housing)
    cutter=g.lathe('_accessory_nut_access_relief',[(.010,.220),(.030,.220),(.030,.084),(.010,.084)],
                   matrix=accessory_root,segments=144)
    g.boolean(housing,cutter);g.finish(housing,.0007)
    mount_nuts=[];mount_studs=[]
    rear_gasket=ring('_accessory_front_gasket',.1117,.139,.1395,.065,'gasket')
    for i in range(12):
        a=math.tau*(i+.5)/12;x=.102*math.cos(a);y=.102*math.sin(a)
        bore(rear,(x,y,.132),.0038*.89,.016)
        bore(rear_gasket,(x,y,.139),.0038*1.08,.008)
        nid=aid+f'.accessory_nut.{i+1:02d}';sid=aid+f'.accessory_stud.{i+1:02d}'
        mount_nuts.append(nid);mount_studs.append(sid)
        stud=g.cylinder('_accessory_mount_stud',.0038,.031,'polished_steel',frame((x,y,.147)))
        part(stud,f'accessory_stud.{i+1:02d}','Accessory mounting stud','polished_steel',
             requires=(nid,'powerplant.accessory.housing'),bevel=.00012)
        g.fastener(nid,aid,frame((x,y,.1395+.010+.001064+.00285)),radius=.0038,kind='nut')
        g.PARTS[nid]['service_motion']=json.dumps([{'translation_in_assembly':[0,0,.012]},
                                                 {'translation_in_assembly':[.04*math.cos(a),.04*math.sin(a),0]}])
        g.fastener(aid+f'.accessory_washer.{i+1:02d}',aid,frame((x,y,.1395+.010+.000532)),
                   radius=.0038,kind='washer',requires=(nid,))
    append_requires(housing,mount_nuts)
    # Opposed blind bores capture the double-ended coupling between the shafts.
    coupling=ring('_keyed_crank_accessory_coupling',.045,.018,.091,material='forged_steel')
    # At this close fit a 32-sided cutter's apothem clips the crank journal.
    # Preserve the nominal bore diameter with a suitably resolved circular wall.
    for radius,z0,z1 in ((.03495,.0178,.0397),(.02815,.0673,.0912)):
        g.boolean(coupling,g.cylinder('_ground_coupling_bore',radius,z1-z0,
                  matrix=frame((0,0,(z0+z1)/2)),segments=96))
    keys=[]
    for tag,shaft_id,radius,z in [('crank','powerplant.rotating.crank.rear',.0348,.030),
                                 ('accessory','powerplant.accessory.input.sleeve',.028,.0785)]:
        shaft=g.PARTS[shaft_id];machine(shaft)
        for obj in (shaft,coupling):
            g.boolean(obj,g.box('_coupling_keyway',(.0042,.0062,.0184),matrix=frame((radius,0,z))))
        g.finish(shaft,.00025)
        key=part(g.box('_coupling_key',(.004,.006,.018),'polished_steel',frame((radius,0,z))),
                 'key.'+tag,tag.title()+' accessory-drive parallel key','polished_steel',
                 requires=(aid+'.coupling',),axis=(1,0,0),bevel=.00006)
        keys.append(key['part_id'])
    part(coupling,'coupling','Keyed crank-to-accessory drive sleeve','forged_steel',
         requires=('powerplant.accessory.input.sleeve',aid+'.cover'),bevel=.0002)
    for tag,z,r in [('front',.009,.0349),('rear',.125,.0281)]:
        part(ring('_rear_support_seal',.0459,z-.006,z+.006,r,'black_enamel'),
             'seal.'+tag,tag.title()+' drive seal cartridge','black_enamel',
             requires=(aid+'.coupling' if tag=='front' else 'powerplant.accessory.input.sleeve',),bevel=.0001)
    part(front,'housing','Rear support casting with dry drive tunnel','cast_alloy',
         requires=[aid+'.cover',aid+'.coupling',*front_bolts],bevel=.0005)
    part(rear,'cover','Rear support cover and accessory mounting flange','cast_alloy',
         requires=['powerplant.accessory.housing',*cover_bolts],bevel=.0005)
    for name,obj,dependency in [('crank_gasket',front_gasket,aid+'.housing'),
                                ('outer_gasket',outer_gasket,aid+'.cover'),
                                ('inner_gasket',inner_gasket,aid+'.cover'),
                                ('accessory_gasket',rear_gasket,'powerplant.accessory.housing')]:
        part(obj,name,name.replace('_',' ').title(),'gasket',requires=(dependency,),bevel=0)
    append_requires(case,[aid+'.housing'])
    accessory=g.ASSEMBLIES['powerplant.accessory']
    accessory['detach_as_assembly_after']=json.dumps(mount_nuts)
    accessory['detach_direction_in_parent']=[-1.0,0.0,0.0]
    accessory['external_disconnects']='Intake, ignition, oil lines and electrical/cooling connections remain unfinished.'
    g.ASSEMBLIES[aid]['unfinished_induction']='Annular chamber reserved; inlet, nine outlet pipes and distribution equipment are not installed.'
    return {'assembly':aid,'part_count':sum(pid.startswith(aid+'.') for pid in g.PARTS),
            'mount_origin':list(root.translation),'accessory_origin':list(accessory.matrix_world.translation),
            'crank_to_input_end_gap_m':.028,'drive_tunnel_radial_gap_m':.001,
            'scope':'Original rear mechanical support and coupling construction; annular induction space is unfinished, no rated operating claim.'}
