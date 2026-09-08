"""Blender MCP: inspect the two original full rock masses under a common review rig."""
from pathlib import Path
import hashlib
import json
import os
import bpy
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[2]


def main():
    assert set(o.name for o in bpy.data.objects)=={'rock_face_01','rock_face_02'}
    out=ROOT/'artifacts/environment/rock-face-review';assert not out.exists();out.mkdir(parents=True)
    scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=24;scene.cycles.use_denoising=True
    scene.render.threads_mode='FIXED';scene.render.threads=12;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG'
    scene.render.resolution_x=1400;scene.render.resolution_y=1100
    scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast';scene.view_settings.exposure=0
    world=bpy.data.worlds.new('Rock_Review_World');world.use_nodes=True;scene.world=world
    world.node_tree.nodes['Background'].inputs['Color'].default_value=(.55,.7,1,1);world.node_tree.nodes['Background'].inputs['Strength'].default_value=.8
    light=bpy.data.lights.new('Rock_Review_Sun','SUN');light.energy=3;light.angle=.05236
    sun=bpy.data.objects.new('Rock_Review_Sun',light);scene.collection.objects.link(sun);sun.rotation_euler=Vector((35,60,-45)).to_track_quat('-Z','Y').to_euler()
    camera=bpy.data.objects.new('Rock_Review_Camera',bpy.data.cameras.new('Rock_Review_Camera'));scene.collection.objects.link(camera);scene.camera=camera;camera.data.lens=45
    views=[]
    for asset,width in [('rock_face_01',7.108),('rock_face_02',4.870)]:
        for other in ['rock_face_01','rock_face_02']:bpy.data.objects[other].hide_render=other!=asset
        for view,eye in [('front',[0,-width*1.5,3]),('oblique',[width*.70,-width*1.2,4])]:
            target=[0,1,2.4];camera.location=eye;camera.rotation_euler=(Vector(target)-camera.location).to_track_quat('-Z','Y').to_euler()
            name=asset+'-'+view;scene.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True)
            views.append(dict(name=name,eye=eye,target=target,lens=45))
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'RockFaceReview.blend'));assert not bpy.data.is_dirty
    result=dict(result='ORIGINAL_ROCK_FACES_REVIEWED',pid=os.getpid(),views=views,geometry_materials_unmodified=True,
                render_rig=dict(engine='Cycles CPU',samples=24,exposure=0,view_transform='AgX Medium High Contrast',sun_energy=3,world_strength=.8),
                files={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in out.iterdir() if f.is_file()})
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n');return result
