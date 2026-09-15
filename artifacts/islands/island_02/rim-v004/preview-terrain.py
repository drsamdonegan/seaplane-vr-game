"""Terrain-only diagnosis after full-scene preview process exited; no beauty claim."""
from pathlib import Path
import json
import os
import bpy
from mathutils import Vector

ROOT = Path('C:/Users/User/Desktop/seaplane-vr-game')
OUT = ROOT/'artifacts/islands/island_02/rim-v004'
CONTROL = Path('D:/SeaplaneVR-Authoring/new-island/aaa03-rim-collar-source-1')


def run(prefix):
    assert prefix in ('before', 'after')
    assert not bpy.data.is_dirty
    p = json.loads((OUT/'config.json').read_text())
    source = ROOT/p['baseline'] if prefix == 'before' else OUT/'DriftwoodCove_Rim.blend'

    def phase(name):
        (CONTROL/('v4-'+prefix+'-terrain-render-phase.json')).write_text(json.dumps(dict(pid=os.getpid(), phase=name, source=str(source)))+'\n')

    phase('open')
    bpy.ops.wm.open_mainfile(filepath=str(source), use_scripts=False, load_ui=False)
    try:
        phase('setup')
        for obj in bpy.data.objects:
            if obj.name.startswith('Island02_Tree_'):
                obj.hide_render = True
        scene = bpy.context.scene
        scene.render.engine = 'BLENDER_WORKBENCH'
        scene.render.resolution_x = p['render']['width']
        scene.render.resolution_y = p['render']['height']
        scene.render.resolution_percentage = 100
        shade = scene.display.shading
        shade.light = 'STUDIO'
        shade.color_type = 'SINGLE'
        shade.single_color = p['render']['single_colour']
        shade.show_shadows = True
        shade.show_cavity = True
        shade.cavity_type = 'BOTH'
        data = bpy.data.cameras.new('RIM_GEOMETRY_REVIEW')
        camera = bpy.data.objects.new(data.name, data)
        scene.collection.objects.link(camera)
        scene.camera = camera
        data.lens = p['render']['lens_mm']
        data.clip_end = 3000
        view = p['views']['rim']
        camera.location = (view['position'][0], -view['position'][1], view['position'][2])
        target = Vector((view['target'][0], -view['target'][1], view['target'][2]))
        camera.rotation_euler = (target-camera.location).to_track_quat('-Z', 'Y').to_euler()
        scene.render.filepath = str(OUT/(prefix+'-terrain-rim.png'))
        bpy.context.view_layer.update()
        phase('render')
        bpy.ops.render.render(write_still=True)
        phase('rendered')
    finally:
        bpy.ops.wm.open_mainfile(filepath=str(source), use_scripts=False, load_ui=False)
    phase('clean_reopen')
    return dict(result='TERRAIN_SOURCE_RENDER', image=str(OUT/(prefix+'-terrain-rim.png')),
                source=str(source), pid=os.getpid(), dirty=bpy.data.is_dirty, scope='Both terrain-only comparison views hide all plants. Source geometry diagnosis, not native or final visual acceptance.')
