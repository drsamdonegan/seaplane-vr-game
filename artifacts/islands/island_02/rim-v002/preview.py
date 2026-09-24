"""Matched source-only views; reopen the trial cleanly after temporary cameras."""
from pathlib import Path
import json
import bpy
from mathutils import Vector

ROOT = Path('C:/Users/User/Desktop/seaplane-vr-game')
OUT = ROOT / 'artifacts/islands/island_02/rim-v002'


def run():
    p = json.loads((OUT/'config.json').read_text())
    trial = OUT/'DriftwoodCove_Rim.blend'
    assert Path(bpy.data.filepath).resolve() == trial.resolve() and not bpy.data.is_dirty
    images = []
    try:
        for prefix, source in [('before', ROOT/p['baseline']), ('after', trial)]:
            bpy.ops.wm.open_mainfile(filepath=str(source), use_scripts=False, load_ui=False)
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
            data = bpy.data.cameras.new('RIM_REVIEW_Camera')
            camera = bpy.data.objects.new(data.name, data)
            scene.collection.objects.link(camera)
            scene.camera = camera
            data.lens = p['render']['lens_mm']
            data.clip_end = 3000
            bpy.ops.mesh.primitive_plane_add(size=2400, location=(0, 0, 0))
            for name, view in p['views'].items():
                # The close rim view isolates the geometry being judged; other views show all plants.
                for obj in bpy.data.objects:
                    if obj.name.startswith('Island02_Tree_'):
                        obj.hide_render = name == 'rim'
                camera.location = (view['position'][0], -view['position'][1], view['position'][2])
                target = Vector((view['target'][0], -view['target'][1], view['target'][2]))
                camera.rotation_euler = (target-camera.location).to_track_quat('-Z', 'Y').to_euler()
                scene.render.filepath = str(OUT/(prefix+'-'+name+'.png'))
                bpy.ops.render.render(write_still=True)
                images.append(scene.render.filepath)
    finally:
        bpy.ops.wm.open_mainfile(filepath=str(trial), use_scripts=False, load_ui=False)
    report = dict(result='RIM_MATCHED_SOURCE_VIEWS', images=images,
                  scope='Neutral source geometry only. Rim close pair hides plants in both views; aerial and inner pairs include all822 unchanged plants. Root support/native qualification pending.',
                  clean_reopen=not bpy.data.is_dirty)
    (OUT/'preview-manifest.json').write_text(json.dumps(report, indent=2)+'\n')
    return report
