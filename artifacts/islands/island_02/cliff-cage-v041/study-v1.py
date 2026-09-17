"""Temporary paired source clay study. No save, export, or topology acceptance."""
from pathlib import Path
import bpy,bmesh,numpy as np,json,hashlib,runpy,math,os
from mathutils import Vector
H=Path(__file__).parent;R=Path('C:/Users/User/Desktop/seaplane-vr-game')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n')
def run(variant):
 assert variant in ('before','strata','weathered');q=json.loads((H/'config.json').read_text());source=R/q['immediate_parent_source'];assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==source.resolve() and sha(source)==q['immediate_parent_sha256']
 assert not (H/('study-'+variant+'.json')).exists();changes=[];images=[]
 try:
  if variant!='before':
   field=runpy.run_path(str(H/'surface-field.py'))['field']
   for sector in ('04','05'):
    name='SM_Island02_Sector_'+sector;o=bpy.data.objects[name];o.data=o.data.copy();mesh=o.data
    if sector=='04':
     # Study resolution only. The existing patch's .4m sampling cannot represent
     # thin beds; a final candidate needs its own constrained topology workflow.
     d=np.load(source.parent/(name+'.npz'));bm=bmesh.new();bm.from_mesh(mesh);bm.faces.ensure_lookup_table();edges={ed for i in d['retopology_faces'] for ed in bm.faces[int(i)].edges};edges=[ed for ed in edges if ed.calc_length()>.12]
     bmesh.ops.subdivide_edges(bm,edges=edges,cuts=2,use_grid_fill=True);bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3]);bm.to_mesh(mesh);bm.free();mesh.update()
    v=np.empty(len(mesh.vertices)*3,np.float32);mesh.vertices.foreach_get('co',v);v=v.reshape(-1,3).astype(float);delta=field(q,v,variant);v[:,0]+=delta;mesh.vertices.foreach_set('co',v.astype(np.float32).ravel());mesh.normals_split_custom_set([(0,0,0)]*len(mesh.loops));mesh.update()
    changes.append(dict(name=name,vertices=len(v),faces=len(mesh.polygons),maximum_displacement_m=float(abs(delta).max()),moved_vertices=int(np.count_nonzero(delta))))
  scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=24;scene.cycles.use_denoising=True;scene.render.threads_mode='FIXED';scene.render.threads=8;scene.render.resolution_x=1120;scene.render.resolution_y=788;scene.render.resolution_percentage=100;scene.view_settings.view_transform='AgX'
  for o in bpy.data.objects:
   if o.name.startswith('Island02_Tree_'):o.hide_render=True
  mat=bpy.data.materials.new('StrataStudyClay');mat.use_nodes=True;bs=mat.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=(.42,.40,.36,1);bs.inputs['Roughness'].default_value=.9;bpy.context.view_layer.material_override=mat
  world=bpy.data.worlds.new('StrataStudyWorld');world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Color'].default_value=(.45,.5,.6,1);world.node_tree.nodes['Background'].inputs['Strength'].default_value=.5;scene.world=world
  light=bpy.data.lights.new('StrataStudySun','SUN');light.energy=3;light.angle=math.radians(3);sun=bpy.data.objects.new(light.name,light);scene.collection.objects.link(sun);sun.rotation_euler=Vector((35,-55,-85)).to_track_quat('-Z','Y').to_euler()
  data=bpy.data.cameras.new('StrataStudyCamera');camera=bpy.data.objects.new(data.name,data);scene.collection.objects.link(camera);scene.camera=camera;data.lens=40;data.clip_end=3000
  for view,pos,aim in [('detail',(30,-174,10),(55,-189,21)),('wide',(0,-113,3.2),(0,-232,27))]:
   target=H/('study-'+variant+'-'+view+'.png');assert not target.exists();camera.location=pos;camera.rotation_euler=(Vector(aim)-camera.location).to_track_quat('-Z','Y').to_euler();scene.render.filepath=str(target);bpy.ops.render.render(write_still=True);images.append(dict(view=view,path=str(target),sha256=sha(target),position=pos,target=aim))
 finally:bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False)
 assert not bpy.data.is_dirty and sha(source)==q['immediate_parent_sha256'];r=dict(result='TEMPORARY_COHERENT_STRATA_STUDY_RESTORED',variant=variant,pid=os.getpid(),images=images,source_sha256=sha(source),source_unchanged=True,changes=changes,geometry_qualified=False,native_accepted=False,field_sha256=sha(H/'surface-field.py'),config_sha256=sha(H/'config.json'))
 write(H/('study-'+variant+'.json'),r);return r
