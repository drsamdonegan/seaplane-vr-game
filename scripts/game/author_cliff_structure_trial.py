"""Bounded base-wall profile experiment, invoked only through Blender MCP."""
from pathlib import Path
import bpy, math, json, hashlib
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'artifacts/environment/cliff-structure-v1'

def smooth(a,b,x):
    t=max(0,min(1,(x-a)/(b-a)));return t*t*(3-2*t)

def prepare():
    source=ROOT/'artifacts/environment/cliff-projection-v1/CliffProjection.blend'
    bpy.ops.wm.open_mainfile(filepath=str(source))
    assert not OUT.exists(),'Preserve prior trial'
    o=bpy.data.objects['SM_NAV_InteriorCliff_02_A']; assert tuple(o.scale)==(1,1,1)
    original=[v.co.copy() for v in o.data.vertices]
    # Explicitly preserve open mesh boundaries, shoreline and upper rim.
    edges={}
    for p in o.data.polygons:
        for e in p.edge_keys: edges[e]=edges.get(e,0)+1
    boundary={i for e,n in edges.items() if n==1 for i in e}
    updates=[]
    for v in o.data.vertices:
        x,y,z=v.co; angle=math.degrees(math.atan2(y-100,x));r=math.hypot(x,y-100)
        weight=smooth(57,63,angle)*(1-smooth(78,84,angle))*smooth(5,10,z)*(1-smooth(28,34,z))
        if not weight or v.index in boundary:continue
        direction=Vector((x/r,(y-100)/r,0))
        hit,loc,_,_=o.ray_cast(Vector((0,100,z)),direction,distance=500)
        if not hit or abs(math.hypot(loc.x,loc.y-100)-r)>.5:continue
        hit0,lo,_,_=o.ray_cast(Vector((0,100,5)),direction,distance=500)
        hit1,hi,_,_=o.ray_cast(Vector((0,100,34)),direction,distance=500)
        if not hit0 or not hit1:continue
        r0=math.hypot(lo.x,lo.y-100);r1=math.hypot(hi.x,hi.y-100)
        target=r0+(r1-r0)*(z-5)/29
        # Break continuous shelves with bounded irregular vertical relief.
        relief=.55*math.sin(x*.31+math.sin(z*.17))+.22*math.sin(x*.83+z*.41)
        delta=max(-1.5,min(1.5,target+relief-r))*weight
        updates.append((v.index,v.co+direction*delta))
    assert updates,'No wall vertices selected'
    for i,co in updates:o.data.vertices[i].co=co
    o.data.update()
    changed=[i for i in range(len(original)) if (o.data.vertices[i].co-original[i]).length>1e-6]
    assert not boundary.intersection(changed)
    assert all(5<original[i].z<34 for i in changed)
    mat=bpy.data.materials.new('StructureNeutralClay');mat.use_nodes=True
    bs=mat.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(.4,.4,.4,1);bs.inputs['Roughness'].default_value=.9
    bpy.context.scene.view_layers[0].material_override=mat
    OUT.mkdir(parents=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'CliffStructure.blend'))
    report=dict(source_cycle=1,source_cap=3,native_cycles=0,scope='Base wall 02_A, angular sector57-84deg from(0,100), z5-34m; not overlay/cladding',changed_vertices=len(changed),max_displacement_m=max((o.data.vertices[i].co-original[i]).length for i in changed),boundary_vertices_preserved=len(boundary),topology_unchanged=True,shore_and_rim_vertices_preserved=True,collision_or_runtime_acceptance=False,source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),candidate_sha256=hashlib.sha256((OUT/'CliffStructure.blend').read_bytes()).hexdigest())
    (OUT/'manifest.json').write_text(json.dumps(report,indent=2)+'\n');return report

def render():
    s=bpy.context.scene;s.camera.location=(0,100,3);s.camera.rotation_euler=(Vector((110,235,20))-s.camera.location).to_track_quat('-Z','Y').to_euler()
    s.cycles.device='CPU';s.cycles.samples=16;s.render.threads_mode='FIXED';s.render.threads=8
    s.render.filepath=str(ROOT/'gates/cliff-structure/trial1-clay.png');bpy.ops.render.render(write_still=True)
    return dict(render=s.render.filepath)
