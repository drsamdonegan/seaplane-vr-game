"""Temporary clay study through Blender MCP; never saves a source candidate."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,runpy,math
from mathutils import Vector
H=Path(__file__).parent;R=Path('C:/Users/User/Desktop/seaplane-vr-game')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def run(variant):
 assert variant in ('outcrops','fractured','aligned');q=json.loads((H/'config.json').read_text());source=R/q['immediate_parent_source'];target=H/('study-'+variant+'.png');assert not target.exists() and not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==source.resolve() and sha(source)==q['immediate_parent_sha256'];q['fractured_masses']['study']='fractured' if variant=='aligned' else variant
 try:
  field=runpy.run_path(str(H/'surface-field.py'))['displacement'];changes=[]
  for name in ('SM_Island02_Sector_04','SM_Island02_Sector_05'):
   o=bpy.data.objects[name]
   if variant=='aligned' and name.endswith('04'):
    report=json.loads((H/'retopology-report.json').read_text());assert sha(H/'retopology-cache.npz')==report['cache_sha256'];d=np.load(H/'retopology-cache.npz');mesh=bpy.data.meshes.new('AlignedOutcropStudy');mesh.from_pydata(d['blender_vertices_m'].tolist(),[],d['triangles'].tolist());mesh.polygons.foreach_set('use_smooth',d['construction_smooth']);mesh.update();o.data=mesh
   else:o.data=o.data.copy();mesh=o.data
   v=np.empty(len(mesh.vertices)*3,np.float32);mesh.vertices.foreach_get('co',v);v=v.reshape(-1,3).astype(float);delta=field(q,v);v[:,0]+=delta;mesh.vertices.foreach_set('co',v.astype(np.float32).ravel());mesh.normals_split_custom_set([(0,0,0)]*len(mesh.loops));mesh.update();changes.append(dict(name=name,maximum_displacement_m=float(abs(delta).max())))
  scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=24;scene.cycles.use_denoising=True;scene.render.threads_mode='FIXED';scene.render.threads=8;scene.render.resolution_x=1120;scene.render.resolution_y=788;scene.render.resolution_percentage=100;scene.view_settings.view_transform='AgX'
  for o in bpy.data.objects:
   if o.name.startswith('Island02_Tree_'):o.hide_render=True
  mat=bpy.data.materials.new('OutcropStudyClay');mat.use_nodes=True;bs=mat.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=(.42,.40,.36,1);bs.inputs['Roughness'].default_value=.9;bpy.context.view_layer.material_override=mat
  world=bpy.data.worlds.new('OutcropStudyWorld');world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Color'].default_value=(.45,.5,.6,1);world.node_tree.nodes['Background'].inputs['Strength'].default_value=.5;scene.world=world
  light=bpy.data.lights.new('OutcropStudySun','SUN');light.energy=3;light.angle=math.radians(3);sun=bpy.data.objects.new(light.name,light);scene.collection.objects.link(sun);sun.rotation_euler=Vector((35,-55,-85)).to_track_quat('-Z','Y').to_euler()
  data=bpy.data.cameras.new('OutcropStudyCamera');camera=bpy.data.objects.new(data.name,data);scene.collection.objects.link(camera);scene.camera=camera;data.lens=40;data.clip_end=3000;camera.location=(30,-174,10);camera.rotation_euler=(Vector((55,-189,21))-camera.location).to_track_quat('-Z','Y').to_euler();scene.render.filepath=str(target);bpy.ops.render.render(write_still=True)
 finally:bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False)
 assert not bpy.data.is_dirty and sha(source)==q['immediate_parent_sha256'];r=dict(result='TEMPORARY_OUTCROP_STUDY_RESTORED',variant=variant,image=str(target),source_sha256=sha(source),source_unchanged=True,changes=changes,geometry_qualified=False,native_accepted=False)
 (H/('study-'+variant+'.json')).write_text(json.dumps(r,indent=2)+'\n');return r
