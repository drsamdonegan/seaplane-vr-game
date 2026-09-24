"""Temporary bed-aligned tessellation on verified positive disks of saved47.

Boundary vertices/edges and every face outside each selected disk are preserved.
Never save the scene; write diagnostic arrays/images and reopen saved47.
"""
from pathlib import Path
import bpy, numpy as np, json, runpy, hashlib, math, os
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent; S=H.with_name('cliff-cage-v047'); SOURCE=S/'DriftwoodCove_CliffCage.blend'
def sha(p):
 with p.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
def write(name,data):(H/name).write_text(json.dumps(data,indent=2)+'\n')
def cross(a,b):return a[...,0]*b[...,1]-a[...,1]*b[...,0]
def run(state):
 assert state in ['before','after']
 q=json.loads((H/'config.json').read_text());assert Path(bpy.data.filepath).resolve()==SOURCE.resolve() and not bpy.data.is_dirty and sha(SOURCE)=='f741542402e94356b694761280c7d5ede184ffa5523d89acdec233413a3417a0';assert len(bpy.data.objects)==840;records=[];images=[]
 try:
  field=runpy.run_path(str(H/'surface-field.py'))
  if state=='after':
   for sector in ['04','05']:
    name='SM_Island02_Sector_'+sector;d=np.load(H/('remesh-'+name+'.npz'));v=d['vertices'];f=d['triangles'];o=bpy.data.objects[name];previous=o.data;mask=np.ones(len(previous.polygons),bool);mask[d['selected_old_faces']]=False;smooth=np.r_[np.array([p.use_smooth for p in previous.polygons])[mask],np.ones(len(d['new_faces']),bool)];mesh=bpy.data.meshes.new(name+'_Edge48');mesh.from_pydata(v.tolist(),[],f.tolist());mesh.update();mesh.polygons.foreach_set('use_smooth',smooth);sharp={tuple(sorted(e.vertices)):e.use_edge_sharp for e in previous.edges};sharp,proof=runpy.run_path(str(H/'explicit-fans.py'))['edges'](f,d['intended_corner_normals'],sharp);mesh.edges.foreach_set('use_edge_sharp',np.array([sharp.get(tuple(sorted(e.vertices)),False) for e in mesh.edges]));mesh.update();mesh.normals_split_custom_set(d['intended_corner_normals'].reshape(-1,3).tolist());mesh.update();o.data=mesh
  scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=24;scene.cycles.use_denoising=True;scene.render.threads_mode='FIXED';scene.render.threads=8;scene.render.resolution_x=1120;scene.render.resolution_y=788;scene.render.resolution_percentage=100;scene.view_settings.view_transform='AgX'
  for o in bpy.data.objects:
   if o.name.startswith('Island02_Tree_'):o.hide_render=True
  mat=bpy.data.materials.new('LayerStudyClay');mat.use_nodes=True;bs=mat.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=(.42,.40,.36,1);bs.inputs['Roughness'].default_value=.9;bpy.context.view_layer.material_override=mat;world=bpy.data.worlds.new('LayerStudyWorld');world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Color'].default_value=(.45,.5,.6,1);world.node_tree.nodes['Background'].inputs['Strength'].default_value=.5;scene.world=world
  light=bpy.data.lights.new('LayerStudySun','SUN');light.energy=3;light.angle=math.radians(3);sun=bpy.data.objects.new(light.name,light);scene.collection.objects.link(sun);sun.rotation_euler=Vector((35,-55,-85)).to_track_quat('-Z','Y').to_euler();data=bpy.data.cameras.new('LayerStudyCamera');camera=bpy.data.objects.new(data.name,data);scene.collection.objects.link(camera);scene.camera=camera;data.lens=18;data.clip_end=3000
  for view,pos,aim in [('focus',(39.54356384277344,-170.6376495361328,14.90040168762207),(46.04356384277344,-174.1376495361328,17.30040168762207))]:
   target=H/f'edge-{state}-{view}.png';assert not target.exists();camera.location=pos;camera.rotation_euler=(Vector(aim)-camera.location).to_track_quat('-Z','Y').to_euler();scene.render.filepath=str(target);bpy.ops.render.render(write_still=True);images.append(dict(path=str(target),sha256=sha(target)))
 finally:bpy.ops.wm.open_mainfile(filepath=str(SOURCE),use_scripts=False,load_ui=False)
 assert not bpy.data.is_dirty;r=dict(result='MATCHED_PARENT47_BASELINE_RESTORED',pid=os.getpid(),state=state,lens_mm=18,records=records,images=images,source_unchanged=True,native_accepted=False);write('edge-'+state+'-study.json',r);return r
