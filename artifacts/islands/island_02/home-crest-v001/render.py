from pathlib import Path
import bpy,json,hashlib
from mathutils import Vector
H=Path(__file__).parent;SOURCE=H/'HomeNaturalCrest.blend'
def main():
 assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==SOURCE.resolve();digest=hashlib.sha256(SOURCE.read_bytes()).hexdigest();scene=bpy.context.scene
 with bpy.data.libraries.load(str(H.with_name('home-lagoon-unify-v001')/'HomeLagoonUnited.blend'),link=False) as (src,dst):dst.objects=[n for n in src.objects if n.startswith('HomeUnited_') and any(k in n for k in ['Beach02A','Rear03','West04'])]
 for o in dst.objects:
  scene.collection.objects.link(o);o.name='Context_'+o.name;o.location.y=90.25;o.hide_render=False;o.hide_set(False)
 with bpy.data.libraries.load(str(H.with_name('home-rim-v001')/'HomeWoodedRim.blend'),link=False) as (src,dst):dst.objects=[n for n in src.objects if n.startswith('HomeRim_R')]
 for o in dst.objects:
  scene.collection.objects.link(o);o.name='Context_'+o.name;o.hide_render=False;o.hide_set(False)
 mat=bpy.data.materials.new('ReviewClay');mat.use_nodes=True;mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.44,.41,.36,1);mat.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.9;scene.view_layers[0].material_override=mat
 camera=bpy.data.objects.new('ReviewCamera',bpy.data.cameras.new('ReviewCamera'));scene.collection.objects.link(camera);scene.camera=camera;camera.data.lens=18
 sun=bpy.data.objects.new('ReviewSun',bpy.data.lights.new('ReviewSun','SUN'));scene.collection.objects.link(sun);sun.data.energy=3;sun.rotation_euler=Vector((.65,.4,-.75)).to_track_quat('-Z','Y').to_euler()
 scene.world=bpy.data.worlds.new('ReviewWorld');scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs['Color'].default_value=(.25,.32,.45,1);scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.65
 scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=12;scene.render.threads_mode='FIXED';scene.render.threads=8;scene.render.resolution_x=1600;scene.render.resolution_y=900;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.view_settings.view_transform='AgX'
 views=json.loads((H/'views.json').read_text())
 def convert(p):return Vector((p[0]/100,-p[1]/100,p[2]/100))
 for name in ['home_water','home_crest']:
  v=views[name];camera.location=convert(v['position_cm']);camera.rotation_euler=(convert(v['target_cm'])-camera.location).to_track_quat('-Z','Y').to_euler()
  for label in ['previous','candidate']:
   for ob in bpy.data.objects:
    if ob.type!='MESH' or ob.name.startswith('Context_'):continue
    ob.hide_render=('Backing' in ob.name) or (ob.name.startswith('Previous_') != (label=='previous'))
   scene.render.filepath=str(H/('clay-'+label+'-'+name+'.png'));bpy.ops.render.render(write_still=True)
 bpy.ops.wm.open_mainfile(filepath=str(SOURCE),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty and hashlib.sha256(SOURCE.read_bytes()).hexdigest()==digest
 return dict(result='CURRENT_CREST_AND_PLATEAU_CLAY_PAIRS_RENDERED',source_sha256=digest,views=['home_water','home_crest'])
