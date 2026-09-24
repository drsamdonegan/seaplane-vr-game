from pathlib import Path
import runpy,json,bpy,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game')
OUT=ROOT/'artifacts/islands/island_02/rim-v010'
def run(mode):
 assert mode in ('before','after') and not bpy.data.is_dirty
 baseline=ROOT/'artifacts/islands/island_02/canopy-v019/DriftwoodCove_Canopy.blend'
 trial=baseline
 bpy.ops.wm.open_mainfile(filepath=str(baseline),use_scripts=False,load_ui=False)
 G=runpy.run_path(str(OUT/'geometry.py'));modify=G['modify'];settings=modify.__globals__['P']

 try:
  records=[]
  if mode=='after':
   for name in settings['targets']: records.append(dict(name=name,**modify(bpy.data.objects[name].data,settings['subdivision_cuts'])))
  scene=bpy.context.scene;scene.render.engine='BLENDER_WORKBENCH'
  scene.render.resolution_x=1280;scene.render.resolution_y=900;scene.render.resolution_percentage=100
  shade=scene.display.shading;shade.light='STUDIO';shade.color_type='OBJECT';shade.single_color=settings['render']['single_colour'];shade.show_shadows=True;shade.show_cavity=True;shade.cavity_type='BOTH'
  plants_shown=[]
  for obj in bpy.data.objects:
   obj.color=(.59,.56,.47,1)
   if obj.name.startswith('Island02_Tree_'):
    obj.hide_render=not(-58<obj.location.x<58 and -313<obj.location.y<-232)
    obj.color=(.12,.20,.05,1)
    if not obj.hide_render:plants_shown.append(obj.name)
  diagnostic_root_moves=[]
  if mode=='after':
   deps=bpy.context.evaluated_depsgraph_get()
   terrain=[o for o in bpy.data.objects if o.type=='MESH' and not o.name.startswith('Island02_Tree_')]
   assert len(terrain)==18
   trees=[(o,BVHTree.FromObject(o,deps)) for o in terrain]
   for name in plants_shown:
    o=bpy.data.objects[name];origin=Vector((o.location.x,o.location.y,200))
    hits=[]
    for ground,bvh in trees:
     pos,norm,face,distance=bvh.ray_cast(ground.matrix_world.inverted()@origin,Vector((0,0,-1)),300)
     if pos is not None:hits.append(ground.matrix_world@pos)
    assert hits,name
    z=max(p.z for p in hits)-.12
    if abs(z-o.location.z)>.001:
     diagnostic_root_moves.append({'name':name,'before_z':o.location.z,'after_z':z})
     o.location.z=z
  data=bpy.data.cameras.new('SPACING_DIAGNOSTIC');cam=bpy.data.objects.new(data.name,data);scene.collection.objects.link(cam);scene.camera=cam;data.lens=40;data.clip_end=3000
  view=settings['views']['rim'];cam.location=(view['position'][0],-view['position'][1],view['position'][2]);target=Vector((view['target'][0],-view['target'][1],view['target'][2]));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
  scene.render.filepath=str(OUT/('context-'+mode+'.png'));bpy.context.view_layer.update();bpy.ops.render.render(write_still=True)
 finally:bpy.ops.wm.open_mainfile(filepath=str(trial),use_scripts=False,load_ui=False)
 report=dict(mode=mode,records=records,diagnostic_root_moves=diagnostic_root_moves,plant_placement_qualified=False,plants_shown=plants_shown,plants_count=len(plants_shown),baseline_restored=True,dirty=bpy.data.is_dirty,scope='Local canopy context; temporary solid source colours. Temporary vertical root alignment for visible plants only; full support/spacing pending. Not saved placement or native acceptance.')
 (OUT/('context-'+mode+'.json')).write_text(json.dumps(report,indent=2)+'\n')
 return report
