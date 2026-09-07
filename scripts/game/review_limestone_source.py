"""Blender MCP: render the inspected coastal scan before any island integration."""
from pathlib import Path
import hashlib
import json
import math
import os
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'artifacts/environment/coastal-cliff-source'
OUT = ROOT / 'artifacts/environment/limestone-source-review'


def main():
    assert Path(bpy.data.filepath) == SOURCE / 'coastal_cliff_01_8k.blend'
    assert not bpy.data.is_dirty and not OUT.exists()
    OUT.mkdir(parents=True)
    provenance = json.loads((SOURCE / 'provenance.json').read_text())
    for name, row in provenance['files'].items():
        assert hashlib.sha256((SOURCE / name).read_bytes()).hexdigest() == row['sha256']
    for obj in bpy.data.objects:
        obj.hide_render = obj.name != 'coastal_cliff_01_LOD0'
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 24
    scene.cycles.use_denoising = True
    scene.render.threads_mode = 'FIXED'
    scene.render.threads = 12
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'
    scene.world = bpy.data.worlds.new('Review_Daylight')
    scene.world.use_nodes = True
    bg = scene.world.node_tree.nodes.get('Background')
    bg.inputs['Color'].default_value = (0.55, 0.7, 1.0, 1)
    bg.inputs['Strength'].default_value = 0.35
    light = bpy.data.lights.new('Review_Sun', 'SUN')
    light.energy = 3.0
    light.angle = math.radians(3)
    sun = bpy.data.objects.new('Review_Sun', light)
    scene.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(25), math.radians(-25), math.radians(-30))
    data = bpy.data.cameras.new('Review_Camera')
    camera = bpy.data.objects.new('Review_Camera', data)
    scene.collection.objects.link(camera)
    scene.camera = camera
    data.lens = 50
    data.clip_end = 1000
    views = [dict(name='source-wide', eye=[0, -145, 22], target=[0, 0, 4], resolution=[1800, 600]),
             dict(name='source-close', eye=[-18, -25, 6], target=[-18, 0, 4], resolution=[1400, 900])]
    for view in views:
        camera.location = view['eye']
        camera.rotation_euler = (Vector(view['target']) - camera.location).to_track_quat('-Z', 'Y').to_euler()
        scene.render.resolution_x, scene.render.resolution_y = view['resolution']
        scene.render.filepath = str(OUT / (view['name'] + '.png'))
        bpy.ops.render.render(write_still=True)
    path = OUT / 'CoastalSourceReview.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(path))
    assert not bpy.data.is_dirty
    result = dict(result='SOURCE_REVIEW_RENDERED', pid=os.getpid(), source=provenance,
                  views=views, engine='Cycles CPU', samples=24, color_transform='AgX Medium High Contrast',
                  native_scene_changed=False, native_visual_cycles_used=0,
                  source_geometry_and_material_unchanged=True,
                  files={p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in OUT.iterdir() if p.is_file()})
    (OUT / 'result.json').write_text(json.dumps(result, indent=2) + '\n')
    return result
