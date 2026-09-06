"""Blender MCP studio preview. Displayed sample angles are NOT flight evidence."""
from pathlib import Path
import hashlib
import json
import math
import bpy
from mathutils import Vector, Quaternion

ROOT=Path(__file__).resolve().parents[3]


def main():
    folder=ROOT/'artifacts/aircraft/tachometer-v1/cycle-1'
    record=json.loads((folder/'candidate.json').read_text())
    source=ROOT/record['blend']
    assert hashlib.sha256(source.read_bytes()).hexdigest()==record['blend_sha256']
    image=folder/'preview-panel.png'
    assert not image.exists()
    bpy.ops.wm.open_mainfile(filepath=str(source))
    names=['Panel','Needle_Airspeed','Needle_Altitude','Needle_VerticalSpeed','Needle_Heading','Needle_Sideslip','Needle_RPM']
    original=[bpy.data.objects[name] for name in names]
    scene=bpy.data.scenes.new('InstrumentLayoutReview')
    bpy.context.window.scene=scene
    for obj in original:
        copy=obj.copy();copy.data=obj.data.copy()
        scene.collection.objects.link(copy)
        copy.matrix_world=obj.matrix_world
        copy.location*=.01;copy.scale*=.01
        if obj.name.startswith('Needle_'):
            # A labelled fixture pose, only for typography/clearance review.
            angle=54 if obj.name=='Needle_RPM' else (0 if obj.name=='Needle_Heading' else 90)
            copy.rotation_mode='QUATERNION'
            copy.rotation_quaternion=Quaternion(Vector((-math.cos(math.pi/6),0,.5)),math.radians(angle))
    world=bpy.data.worlds.new('InstrumentReviewWorld');world.use_nodes=True
    world.node_tree.nodes['Background'].inputs['Strength'].default_value=.25
    scene.world=world
    for i,pos in enumerate(((.65,-.7,1.7),(.8,.8,1.2))):
        light=bpy.data.lights.new('PanelStudio'+str(i),'AREA');light.energy=70 if i==0 else 35;light.size=1.0
        obj=bpy.data.objects.new(light.name,light);scene.collection.objects.link(obj);obj.location=pos
        obj.rotation_euler=(Vector((1.6,0,.85))-obj.location).to_track_quat('-Z','Y').to_euler()
    camera=bpy.data.cameras.new('PanelReviewCamera');obj=bpy.data.objects.new(camera.name,camera)
    scene.collection.objects.link(obj)
    obj.location=(.734,0,1.35)
    obj.rotation_euler=(Vector((1.6,0,.85))-obj.location).to_track_quat('-Z','Y').to_euler()
    camera.type='ORTHO';camera.ortho_scale=.75;camera.clip_start=.001;scene.camera=obj
    scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=24;scene.cycles.use_denoising=True
    scene.render.threads_mode='FIXED';scene.render.threads=12
    scene.render.resolution_x=1500;scene.render.resolution_y=850;scene.render.resolution_percentage=100
    scene.view_settings.view_transform='AgX';scene.render.filepath=str(image)
    bpy.ops.render.render(write_still=True)
    bpy.ops.wm.open_mainfile(filepath=str(source))
    result={'image':str(image),'source_sha256':record['blend_sha256'],
            'kind':'STUDIO_LAYOUT_ONLY','sample_needles':'RPM1900=54deg; heading0deg; other four90deg; DATA flag omitted',
            'renderer':'Cycles CPU 24 samples','image_sha256':hashlib.sha256(image.read_bytes()).hexdigest()}
    (folder/'preview-panel.json').write_text(json.dumps(result,indent=2)+'\n')
    return result
