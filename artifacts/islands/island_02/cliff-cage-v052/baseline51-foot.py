"""Temporary3D surface study on49 topology, with explicit end-cap/root protection."""
from pathlib import Path
import bpy,numpy as np,json,runpy,hashlib,math,os
from mathutils import Vector
from mathutils.kdtree import KDTree
H=Path(__file__).parent;S=H.with_name('cliff-cage-v051');SOURCE=S/'DriftwoodCove_CliffCage.blend'
def sha(p):
 with p.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
def write(name,r):(H/name).write_text(json.dumps(r,indent=2)+'\n')
def unit(a):return a/np.linalg.norm(a,axis=-1)[...,None]
def run():
 assert Path(bpy.data.filepath).resolve()==SOURCE.resolve() and not bpy.data.is_dirty
 images=[]
 try:
  scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=24;scene.cycles.use_denoising=True;scene.render.threads_mode='FIXED';scene.render.threads=8;scene.render.resolution_x=1120;scene.render.resolution_y=788;scene.render.resolution_percentage=100;scene.view_settings.view_transform='AgX'
  for o in bpy.data.objects:
   if o.name.startswith('Island02_Tree_'):o.hide_render=True
  mat=bpy.data.materials.new('LowerStudyClay');mat.use_nodes=True;bs=mat.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=(.42,.4,.36,1);bs.inputs['Roughness'].default_value=.9;bpy.context.view_layer.material_override=mat;world=bpy.data.worlds.new('LowerStudyWorld');world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Color'].default_value=(.45,.5,.6,1);world.node_tree.nodes['Background'].inputs['Strength'].default_value=.5;scene.world=world
  light=bpy.data.lights.new('LowerStudySun','SUN');light.energy=3;light.angle=math.radians(3);sun=bpy.data.objects.new(light.name,light);scene.collection.objects.link(sun);sun.rotation_euler=Vector((35,-55,-85)).to_track_quat('-Z','Y').to_euler();data=bpy.data.cameras.new('LowerStudyCamera');camera=bpy.data.objects.new(data.name,data);scene.collection.objects.link(camera);scene.camera=camera;data.lens=40;data.clip_end=3000
  for label,pos,aim in [('foot',(28,-180,3.5),(49,-193,7))]:
   target=H/('baseline51-'+label+'.png');assert not target.exists();camera.location=pos;camera.rotation_euler=(Vector(aim)-camera.location).to_track_quat('-Z','Y').to_euler();scene.render.filepath=str(target);bpy.ops.render.render(write_still=True);images.append(dict(path=str(target),sha256=sha(target)))
 finally:bpy.ops.wm.open_mainfile(filepath=str(SOURCE),use_scripts=False,load_ui=False)
 r=dict(result='SOURCE51_MATCHED_FOOT_BASELINE_RESTORED',images=images,source_sha256=sha(SOURCE));write('baseline51-foot.json',r);return r
