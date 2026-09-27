from pathlib import Path
import bpy,json
from mathutils import Vector
H=Path(__file__).parent;SOURCE=H/'HomeUpperLimestone04.blend'
def main():
 assert Path(bpy.data.filepath).resolve()==SOURCE.resolve() and not bpy.data.is_dirty
 scene=bpy.context.scene;old=bpy.data.objects['Previous_Plateau'];new=bpy.data.objects['HomeUpperLimestone04'];clay=bpy.data.materials.new('ReviewClay');clay.use_nodes=True;p=clay.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(.48,.44,.36,1);p.inputs['Roughness'].default_value=.9;scene.view_layers[0].material_override=clay
 camera=bpy.data.objects.new('ReviewCamera',bpy.data.cameras.new('ReviewCamera'));scene.collection.objects.link(camera);scene.camera=camera;camera.data.lens=40;camera.data.clip_end=5000
 sun=bpy.data.objects.new('ReviewSun',bpy.data.lights.new('ReviewSun','SUN'));scene.collection.objects.link(sun);sun.data.energy=3;sun.rotation_euler=Vector((-.55,.25,-.8)).to_track_quat('-Z','Y').to_euler();scene.world=bpy.data.worlds.new('ReviewWorld');scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs['Color'].default_value=(.25,.32,.45,1);scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.65
 scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=12;scene.render.threads_mode='FIXED';scene.render.threads=8;scene.render.resolution_x=1400;scene.render.resolution_y=850;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.view_settings.view_transform='AgX'
 views=json.loads((H/'views.json').read_text())
 for view in ['root_outer_wide','rim_coast']:
  row=views[view];position=Vector((row['position_cm'][0]*.01,-row['position_cm'][1]*.01,row['position_cm'][2]*.01));target=Vector((row['target_cm'][0]*.01,-row['target_cm'][1]*.01,row['target_cm'][2]*.01));camera.location=position;camera.rotation_euler=(target-position).to_track_quat('-Z','Y').to_euler()
  for label in ['previous','candidate']:
   old.hide_render=label!='previous';new.hide_render=label!='candidate';scene.render.filepath=str(H/(label+'-clay04-'+view+'.png'));assert not Path(scene.render.filepath).exists();bpy.ops.render.render(write_still=True)
 bpy.ops.wm.open_mainfile(filepath=str(SOURCE),load_ui=False,use_scripts=False);assert not bpy.data.is_dirty;return dict(result='FOUR_MATCHED_CLAY_VIEWS_RENDERED_SOURCE_RESTORED')
