"""Matched neutral source-only geometry views, isolated from production scene assets."""
from pathlib import Path
import bpy,numpy as np,json,os,math,hashlib
from mathutils import Vector
H=Path(__file__).parent

def run():
 assert not bpy.data.is_dirty
 original=bpy.data.filepath;p=np.load(H/'retreat-patch.npz');faces=p['faces'];vi=np.arange(len(p['vertices']));v=p['original_vertices'];outputs=[]
 try:
  scene=bpy.data.scenes.new('AAA133_SurfacePreview');scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=24;scene.cycles.use_denoising=True
  scene.render.resolution_x=1280;scene.render.resolution_y=900;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.render.film_transparent=False
  scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast'
  world=bpy.data.worlds.new('AAA133_NeutralWorld');world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Color'].default_value=(.17,.20,.24,1);world.node_tree.nodes['Background'].inputs['Strength'].default_value=.5;scene.world=world
  material=bpy.data.materials.new('AAA133_NeutralSediment');material.use_nodes=True;bsdf=material.node_tree.nodes.get('Principled BSDF');bsdf.inputs['Base Color'].default_value=(.47,.44,.37,1);bsdf.inputs['Roughness'].default_value=.8
  light=bpy.data.lights.new('AAA133_Sun','SUN');light.energy=2.5;light.angle=.08;obj=bpy.data.objects.new(light.name,light);scene.collection.objects.link(obj);obj.rotation_euler=(math.radians(38),math.radians(-18),math.radians(-22))
  camdata=bpy.data.cameras.new('AAA133_Camera');cam=bpy.data.objects.new(camdata.name,camdata);scene.collection.objects.link(cam);scene.camera=cam;camdata.clip_start=.05;camdata.clip_end=500;camdata.lens=26
  obj=bpy.data.objects.new('AAA133_Surface',bpy.data.meshes.new('AAA133_EmptySurface'));scene.collection.objects.link(obj)
  cameras=[('oblique',[-34,-194,13],[0,-224,-1]),('close',[28,-222,2.4],[0,-225,.1])]
  for label,vertices in [('before',p['original_vertices']),('after',p['vertices'])]:
   mesh=bpy.data.meshes.new('AAA133_'+label);mesh.from_pydata(vertices[vi].tolist(),[],faces.tolist());mesh.materials.append(material);mesh.update();obj.data=mesh
   for polygon in mesh.polygons:polygon.use_smooth=True
   for name,position,target in cameras:
    cam.location=position;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();path=H/(label+'-neutral-'+name+'.png');assert not path.exists();scene.render.filepath=str(path);bpy.ops.render.render(write_still=True,scene=scene.name)
    with path.open('rb') as stream:digest=hashlib.file_digest(stream,'sha256').hexdigest()
    outputs.append(dict(label=label,view=name,path=str(path),sha256=digest,camera=position,target=target))
 finally:
  bpy.ops.wm.open_mainfile(filepath=original,use_scripts=False,load_ui=False)
 assert not bpy.data.is_dirty
 r=dict(result='NEUTRAL_SOURCE_PREVIEWS_RENDERED',pid=os.getpid(),outputs=outputs,source_restored_clean=True,scope='Isolated sediment surface, neutral material and smooth geometric normals; no water/props/cliffs. Supporting shape study only, not Unreal quality acceptance.',whole_goal_accepted=False)
 (H/'neutral-preview.json').write_text(json.dumps(r,indent=2)+'\n');return r
