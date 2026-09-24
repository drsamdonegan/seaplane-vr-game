"""Temporary Blender Workbench composition views; reopen the untouched saved source."""
from pathlib import Path
import json
import bpy
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[2]
def main():
    p=json.loads((ROOT/'scripts/game/new_island_canopy_v3.json').read_text());out=ROOT/p['source_directory'];source=out/p['blend_name']
    assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty
    scene=bpy.context.scene;scene.render.engine='BLENDER_WORKBENCH'
    scene.render.resolution_x=1280;scene.render.resolution_y=900;scene.render.resolution_percentage=100
    shade=scene.display.shading;shade.light='STUDIO';shade.color_type='OBJECT';shade.show_shadows=True
    shade.show_cavity=True;shade.cavity_type='BOTH';shade.background_type='WORLD'
    if scene.world is None:scene.world=bpy.data.worlds.new('REVIEW_ONLY_WORLD')
    scene.world.color=(.09,.16,.22)
    for o in bpy.data.objects:
        if o.name.startswith('SM_Island02'):o.color=(.58,.54,.43,1)
    bpy.ops.mesh.primitive_plane_add(size=6000,location=(0,0,-.02));bpy.context.object.color=(.018,.19,.24,1)
    camera=bpy.data.objects.new('Canopy_Review',bpy.data.cameras.new('Canopy_Review'));scene.collection.objects.link(camera)
    scene.camera=camera;camera.data.lens=18;camera.data.clip_end=10000
    views=json.loads((ROOT/'scripts/game/new_island_art_views.json').read_text())['views'];images=[]
    for name in ('whole_island','lagoon_overhead','entrance_taxi','inner_wall'):
        v=views[name];camera.location=Vector((v['position'][0],-v['position'][1],v['position'][2]));target=Vector((v['target'][0],-v['target'][1],v['target'][2]))
        camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler();scene.render.filepath=str(out/(name+'-source.png'))
        bpy.ops.render.render(write_still=True);images.append(scene.render.filepath)
    bpy.ops.wm.open_mainfile(filepath=str(source));assert not bpy.data.is_dirty
    return dict(result='CANOPY_SOURCE_PREVIEWS',images=images,scope='Blender composition only; actual Unreal appearance still required')
