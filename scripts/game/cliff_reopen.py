"""Player-view structural cliff continuation; Blender MCP only for scene edits."""
from pathlib import Path
import bpy, numpy as np, json, hashlib, math, collections
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'artifacts/environment/lagoon-reshape-v1/LagoonReshape.blend'
WORK=ROOT/'gates/cliff-reopen'

def inspect():
    assert Path(bpy.data.filepath).resolve()==SOURCE.resolve() and not bpy.data.is_dirty
    o=bpy.data.objects['SM_NAV_InteriorCliff_02_A']
    samples=[]
    for x in [2,10,25,40,60,79.65,90,98]:
        row=[]
        for z in [0,2,5,10,15,20,25,30,35,40,45]:
            hit,loc,normal,face=o.ray_cast(Vector((x,150,z)),Vector((0,1,0)),distance=300)
            row.append(dict(z=z,hit=hit,y=loc.y if hit else None,normal=list(normal) if hit else None))
        samples.append(dict(x=x,profile=row))
    tests=[]
    for amin,amax,zmin,zmax,rmax in [(53,89,2,40,180),(55,88,3,40,180),(57,84,5,34,125)]:
        selected=set()
        for p in o.data.polygons:
            c=p.center;a=math.degrees(math.atan2(c.y-100,c.x));r=math.hypot(c.x,c.y-100)
            if amin<a<amax and zmin<c.z<zmax and 75<r<rmax:selected.add(p.index)
        ef=collections.defaultdict(list)
        for p in o.data.polygons:
            for edge in p.edge_keys:ef[edge].append(p.index)
        border=[e for e,fs in ef.items() if sum(f in selected for f in fs)==1]
        adj=collections.defaultdict(list)
        for a,b in border:adj[a].append(b);adj[b].append(a)
        tests.append(dict(domain=[amin,amax,zmin,zmax,rmax],selected=len(selected),boundary_vertices=len(adj),degrees=dict(collections.Counter(len(v) for v in adj.values())),bounds=[[min(o.data.vertices[i].co[k] for i in adj),max(o.data.vertices[i].co[k] for i in adj)] for k in range(3)]))
    result=dict(source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),objects=len(bpy.data.objects),profiles=samples,patch_domains=tests,
                material_names=[m.name for m in o.data.materials],cameras=[o.name for o in bpy.data.objects if o.type=='CAMERA'])
    (WORK/'source-inspection.json').write_text(json.dumps(result,indent=2)+'\n')
    return result

def review_setup():
    scene=bpy.context.scene
    for o in scene.objects:
        o.hide_render=not (o.type=='MESH' and o.name in ['SM_NAV_InteriorCliff_01','SM_NAV_InteriorCliff_02_A','SM_NAV_InteriorCliff_02_B','SM_NAV_InteriorCliff_03','SM_NAV_InteriorCliff_04','SM_NAV_Beach'])
    mat=bpy.data.materials.new('CliffReview_Neutral');mat.use_nodes=True
    bs=mat.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(.44,.44,.44,1);bs.inputs['Roughness'].default_value=.85
    scene.view_layers[0].material_override=mat
    world=bpy.data.worlds.new('CliffReview_World');world.use_nodes=True
    world.node_tree.nodes['Background'].inputs['Color'].default_value=(.62,.72,.9,1)
    world.node_tree.nodes['Background'].inputs['Strength'].default_value=.35;scene.world=world
    sun_data=bpy.data.lights.new('CliffReview_Sun','SUN');sun_data.energy=2.5;sun_data.angle=math.radians(3)
    sun=bpy.data.objects.new('CliffReview_Sun',sun_data);scene.collection.objects.link(sun)
    sun.rotation_euler=Vector((.5,.45,-.75)).to_track_quat('-Z','Y').to_euler()
    camera_data=bpy.data.cameras.new('CliffReview_Player');camera=bpy.data.objects.new('CliffReview_Player',camera_data);scene.collection.objects.link(camera);scene.camera=camera
    scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=24
    scene.render.threads_mode='FIXED';scene.render.threads=8
    scene.render.resolution_x=1600;scene.render.resolution_y=900;scene.render.resolution_percentage=100
    scene.view_settings.view_transform='AgX';scene.view_settings.exposure=0
    scene.render.image_settings.file_format='PNG'

def render(name,wide=False):
    scene=bpy.context.scene;camera=scene.camera
    camera.location=(79.65,190,2.95) if not wide else (79.65,135,3)
    aim=Vector((79.65,255,18)) if not wide else Vector((60,235,20))
    camera.rotation_euler=(aim-camera.location).to_track_quat('-Z','Y').to_euler();camera.data.lens=22
    scene.render.filepath=str(WORK/(name+'.png'));bpy.ops.render.render(write_still=True)
    return dict(image=scene.render.filepath,camera_m=list(camera.location),aim_m=list(aim),source_only=True)
