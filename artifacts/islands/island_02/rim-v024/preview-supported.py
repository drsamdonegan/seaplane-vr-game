from pathlib import Path
import bpy,json,hashlib
from mathutils import Vector
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');OUT=ROOT/'artifacts/islands/island_02/rim-v024'
def run():
 source=OUT/'DriftwoodCove_Rim.blend'
 assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty
 assert hashlib.sha256(source.read_bytes()).hexdigest()==json.loads((OUT/'manifest.json').read_text())['source_sha256']
 shown=[o.name for o in bpy.data.objects if o.name.startswith('Island02_Tree_') and -104<o.location.x<40 and -332<o.location.y<-225]
 settings=json.loads((ROOT/'artifacts/islands/island_02/rim-v023/config.json').read_text())
 try:
  scene=bpy.context.scene;scene.render.engine='BLENDER_WORKBENCH';scene.render.resolution_x=1280;scene.render.resolution_y=900;scene.render.resolution_percentage=100
  shade=scene.display.shading;shade.light='STUDIO';shade.color_type='OBJECT';shade.show_shadows=True;shade.show_cavity=True;shade.cavity_type='BOTH'
  for obj in bpy.data.objects:
   obj.color=(.59,.56,.47,1)
   if obj.name.startswith('Island02_Tree_'):obj.hide_render=obj.name not in shown;obj.color=(.12,.20,.05,1)
  data=bpy.data.cameras.new('SUPPORTED_SOURCE_REVIEW');cam=bpy.data.objects.new(data.name,data);scene.collection.objects.link(cam);scene.camera=cam;data.lens=18;data.sensor_width=36;data.sensor_fit='HORIZONTAL';data.clip_end=3000
  view=settings['views']['close'];cam.location=(view['position'][0],-view['position'][1],view['position'][2]);target=Vector((view['target'][0],-view['target'][1],view['target'][2]));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
  scene.render.filepath=str(OUT/'context-supported.png');bpy.context.view_layer.update();bpy.ops.render.render(write_still=True)
 finally:bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False)
 result=dict(result='SUPPORTED_SOURCE_CONTEXT_CAPTURED',shown_plants=len(shown),actual_saved_poses=True,temporary_plant_moves=False,source_reopened_clean=not bpy.data.is_dirty)
 (OUT/'context-supported.json').write_text(json.dumps(result,indent=2)+'\n');return result
