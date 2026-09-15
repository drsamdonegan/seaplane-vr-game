from pathlib import Path
import bpy,json
from mathutils import Vector
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game')
OUT=ROOT/'artifacts/islands/island_02/hero-wall-v010'
def run(views=('inner_wall',)):
 source=OUT/'DriftwoodCove_HeroWall.blend';assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty
 try:
  scene=bpy.context.scene;scene.render.engine='BLENDER_WORKBENCH';scene.render.resolution_x=1280;scene.render.resolution_y=900;scene.render.resolution_percentage=100
  shade=scene.display.shading;shade.light='STUDIO';shade.color_type='SINGLE';shade.single_color=(.45,.44,.40);shade.show_shadows=True;shade.show_cavity=True;shade.cavity_type='BOTH'
  data=bpy.data.cameras.new('REVIEW_Camera');camera=bpy.data.objects.new(data.name,data);scene.collection.objects.link(camera);scene.camera=camera;data.lens=40;data.clip_end=3000
  bpy.ops.mesh.primitive_plane_add(size=2400,location=(0,0,0))
  defined=json.loads((ROOT/'scripts/game/new_island_art_views.json').read_text())['views'];defined['rock_detail']={'position':[-12,206,4],'target':[-15,244,24]};images=[]
  for name in views:
   view=defined[name];camera.location=(view['position'][0],-view['position'][1],view['position'][2]);target=Vector((view['target'][0],-view['target'][1],view['target'][2]));camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler();scene.render.filepath=str(OUT/(name+'-source.png'));bpy.ops.render.render(write_still=True);images.append(scene.render.filepath)
 finally:bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False)
 return {'result':'HERO_SOURCE_PREVIEW','images':images,'scope':'Source geometry comparison, not native acceptance'}
