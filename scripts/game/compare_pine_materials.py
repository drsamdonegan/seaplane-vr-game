"""Matched CPU witness for the restored pine material inputs; no saved-scene edits."""
from pathlib import Path
import hashlib
import json
import math
import os
import time
import bpy
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'gates/pine-material-parity'

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def main(which):
    assert which in ['before','after','before-close','after-close'] and not bpy.data.is_dirty
    output=OUT/(which+'.png');receipt=OUT/(which+'.json');assert not output.exists() and not receipt.exists()
    after=which.startswith('after')
    source=ROOT/('artifacts/environment/pine-material-source-v1/PineMaterialSource.blend' if after else 'artifacts/environment/pine-branch-repair-v1/PineBranchRepair.blend')
    name='SM_PineMaterial_B' if after else 'SM_PineBranchRepair_B'
    digest=sha(source);bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False)
    result={'which':which,'pid':os.getpid(),'source':source.relative_to(ROOT).as_posix(),'source_sha256':digest,'scope':'Source material comparison, not native or AAA acceptance','rendered':False}
    try:
        scene=bpy.context.scene
        for obj in bpy.data.objects:obj.hide_render=True
        src=bpy.data.objects[name];tree=src.copy();tree.data=src.data.copy();scene.collection.objects.link(tree)
        tree.hide_render=False;tree.hide_viewport=False;tree.hide_set(False);tree.parent=None
        tree.location=(0,0,-min(v.co.z for v in tree.data.vertices));tree.rotation_euler=(0,0,0);tree.scale=(1,1,1)
        bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.015))
        floor=bpy.context.object;mat=bpy.data.materials.new('Comparison neutral floor');mat.use_nodes=True
        mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.18,.18,.18,1)
        mat.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.9;floor.data.materials.append(mat)
        world=bpy.data.worlds.new('Comparison sky');world.use_nodes=True
        world.node_tree.nodes['Background'].inputs['Color'].default_value=(.65,.75,1,1)
        world.node_tree.nodes['Background'].inputs['Strength'].default_value=.35;scene.world=world
        light=bpy.data.lights.new('Comparison sun','SUN');light.energy=3;light.angle=math.radians(.526)
        sun=bpy.data.objects.new('Comparison sun',light);scene.collection.objects.link(sun)
        sun.rotation_euler=Vector((2,3,-5)).to_track_quat('-Z','Y').to_euler()
        camera_data=bpy.data.cameras.new('Comparison camera');camera=bpy.data.objects.new('Comparison camera',camera_data);scene.collection.objects.link(camera)
        close=which.endswith('-close');camera.location=(8,-11,5)
        target=Vector((0,0,2.9 if close else 2.5));camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler()
        camera_data.type='ORTHO';camera_data.ortho_scale=2 if close else 7;scene.camera=camera
        scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=32;scene.cycles.seed=120913;scene.cycles.use_denoising=False
        scene.cycles.transparent_max_bounces=24;scene.cycles.max_bounces=8;scene.cycles.diffuse_bounces=4;scene.cycles.glossy_bounces=4;scene.cycles.transmission_bounces=8
        scene.render.threads_mode='FIXED';scene.render.threads=4;scene.render.resolution_x=896;scene.render.resolution_y=896;scene.render.resolution_percentage=100
        scene.render.image_settings.file_format='PNG';scene.render.film_transparent=False
        scene.view_settings.view_transform='AgX';scene.view_settings.look='None';scene.view_settings.exposure=0;scene.view_settings.gamma=1
        if hasattr(scene,'use_nodes'):scene.use_nodes=False
        scene.render.filepath=str(output)
        result['render']={'engine':'CYCLES','device':'CPU','samples':32,'threads':4,'seed':120913,'denoising':False,'resolution':[896,896],'camera_location':list(camera.location),'target':list(target),'ortho_scale':camera_data.ortho_scale,'sun_vector':[2,3,-5],'sun_energy':3,'sun_angle_degrees':.526,'world_strength':.35,'world_color':[.65,.75,1,1],'view':'AgX/None','exposure':0,'gamma':1,'max_bounces':8,'diffuse_bounces':4,'glossy_bounces':4,'transmission_bounces':8,'transparent_max_bounces':24}
        receipt.write_text(json.dumps(result,indent=2),encoding='utf-8');start=time.monotonic();bpy.ops.render.render(write_still=True)
        result.update(rendered=True,seconds=time.monotonic()-start,image_sha256=sha(output))
    finally:
        bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False)
        result.update(source_unchanged=sha(source)==digest,dirty_after=bpy.data.is_dirty)
        receipt.write_text(json.dumps(result,indent=2),encoding='utf-8')
    assert result['source_unchanged'] and not result['dirty_after']
    return {'result':'PINE_MATERIAL_CPU_WITNESS','image':str(output),'seconds':result['seconds'],'dirty':False}
