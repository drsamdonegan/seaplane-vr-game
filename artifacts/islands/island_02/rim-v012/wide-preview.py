from pathlib import Path
import runpy,json,bpy,numpy as np
from mathutils import Vector
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game')
OUT=ROOT/'artifacts/islands/island_02/rim-v012'
def run(mode):
 assert mode in ('forms','before','aerial','aerial-before') and not bpy.data.is_dirty
 baseline=ROOT/'artifacts/islands/island_02/canopy-v019/DriftwoodCove_Canopy.blend'
 trial=baseline
 bpy.ops.wm.open_mainfile(filepath=str(baseline),use_scripts=False,load_ui=False)
 G=runpy.run_path(str(OUT/'geometry.py'));modify=G['modify'];settings=modify.__globals__['P']

 try:
  records=[]
  if mode in ('forms','aerial'):
   for name in settings['targets']: records.append(dict(name=name,**modify(bpy.data.objects[name].data,settings['subdivision_cuts'])))
  assert all(r['normals_pass'] and r['closed'] for r in records)
  scene=bpy.context.scene;scene.render.engine='BLENDER_WORKBENCH'
  scene.render.resolution_x=1280;scene.render.resolution_y=900;scene.render.resolution_percentage=100
  shade=scene.display.shading;shade.light='STUDIO';shade.color_type='SINGLE';shade.single_color=settings['render']['single_colour'];shade.show_shadows=True;shade.show_cavity=True;shade.cavity_type='BOTH'
  for obj in bpy.data.objects:
   if obj.name.startswith('Island02_Tree_'):obj.hide_render=True
  data=bpy.data.cameras.new('SPACING_DIAGNOSTIC');cam=bpy.data.objects.new(data.name,data);scene.collection.objects.link(cam);scene.camera=cam;data.lens=18 if mode.startswith('aerial') else 40;data.clip_end=3000
  view=settings['views']['aerial' if mode.startswith('aerial') else 'rim'];cam.location=(view['position'][0],-view['position'][1],view['position'][2]);target=Vector((view['target'][0],-view['target'][1],view['target'][2]));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
  scene.render.filepath=str(OUT/('diagnostic-'+mode+'.png'));bpy.context.view_layer.update();bpy.ops.render.render(write_still=True)
 finally:bpy.ops.wm.open_mainfile(filepath=str(trial),use_scripts=False,load_ui=False)
 report=dict(mode=mode,records=records,baseline_restored=True,dirty=bpy.data.is_dirty)
 (OUT/('diagnostic-'+mode+'.json')).write_text(json.dumps(report,indent=2)+'\n')
 return report
