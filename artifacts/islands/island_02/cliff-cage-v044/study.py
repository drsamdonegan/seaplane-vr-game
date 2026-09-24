"""Temporary fixed-geometry split-normal comparison; always restore saved43."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,runpy,math,os
from mathutils import Vector
H=Path(__file__).parent;S=H.with_name('cliff-cage-v043');SOURCE=S/'DriftwoodCove_CliffCage.blend'
def sha(p):
 with p.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
def run(degrees):
 q=json.loads((H/'config.json').read_text());assert degrees in q['shading_study']['angles_degrees'];assert Path(bpy.data.filepath).resolve()==SOURCE.resolve() and not bpy.data.is_dirty and sha(SOURCE)==q['immediate_parent_sha256'];assert not (H/f'study{degrees}.json').exists();images=[];records=[]
 try:
  rows,proof=runpy.run_path(str(H/'split-normal-field.py'))['compute'](degrees)
  for row in rows:
   name=row['name'];o=bpy.data.objects[name];old=o.data;o.data=old.copy();mesh=o.data;mask=np.zeros(len(mesh.polygons),bool);mask[row['selected_faces']]=True;smooth=np.array([f.use_smooth for f in mesh.polygons]);smooth[mask]=True;mesh.polygons.foreach_set('use_smooth',smooth);mesh.normals_split_custom_set(row['target'].reshape(-1,3).tolist());mesh.update()
   d=np.load(S/(name+'.npz'));v=np.array([tuple(x.co) for x in mesh.vertices],np.float32);f=np.array([tuple(x.vertices) for x in mesh.polygons],np.int32);uv=np.array([tuple(x.uv) for x in mesh.uv_layers.active.data],np.float32).reshape(-1,3,2);assert np.array_equal(v,d['blender_vertices_m']) and np.array_equal(f,d['triangles']) and np.array_equal(uv,d['uv'])
   actual=np.array([tuple(x.vector) for x in mesh.corner_normals],float).reshape(-1,3,3);actual/=np.linalg.norm(actual,axis=2)[:,:,None];target=row['target'].astype(float);target/=np.linalg.norm(target,axis=2)[:,:,None];error=np.degrees(np.arccos(np.clip(np.einsum('ijk,ijk->ij',actual,target),-1,1)));records.append(dict(name=name,selected_faces=len(row['selected_faces']),maximum_intended_to_encoded_error_degrees=float(error.max()),maximum_smoothing_deviation_degrees=row['maximum_smoothing_deviation_degrees'],geometry_topology_uv_exact=True))
   np.savez_compressed(H/f'target{degrees}-{name}.npz',intended_normals=row['target'],selected_faces=row['selected_faces'])
  scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=24;scene.cycles.use_denoising=True;scene.render.threads_mode='FIXED';scene.render.threads=8;scene.render.resolution_x=1120;scene.render.resolution_y=788;scene.render.resolution_percentage=100;scene.view_settings.view_transform='AgX'
  for o in bpy.data.objects:
   if o.name.startswith('Island02_Tree_'):o.hide_render=True
  mat=bpy.data.materials.new('NormalStudyClay');mat.use_nodes=True;bs=mat.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=(.42,.40,.36,1);bs.inputs['Roughness'].default_value=.9;bpy.context.view_layer.material_override=mat;world=bpy.data.worlds.new('NormalStudyWorld');world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Color'].default_value=(.45,.5,.6,1);world.node_tree.nodes['Background'].inputs['Strength'].default_value=.5;scene.world=world
  light=bpy.data.lights.new('NormalStudySun','SUN');light.energy=3;light.angle=math.radians(3);sun=bpy.data.objects.new(light.name,light);scene.collection.objects.link(sun);sun.rotation_euler=Vector((35,-55,-85)).to_track_quat('-Z','Y').to_euler();data=bpy.data.cameras.new('NormalStudyCamera');camera=bpy.data.objects.new(data.name,data);scene.collection.objects.link(camera);scene.camera=camera;data.lens=40;data.clip_end=3000
  for view,pos,aim in [('detail',(30,-174,10),(55,-189,21)),('context',(0,-160,9),(49,-194,19))]:
   target=H/f'study{degrees}-{view}.png';assert not target.exists();camera.location=pos;camera.rotation_euler=(Vector(aim)-camera.location).to_track_quat('-Z','Y').to_euler();scene.render.filepath=str(target);bpy.ops.render.render(write_still=True);images.append(dict(view=view,path=str(target),sha256=sha(target)))
 finally:bpy.ops.wm.open_mainfile(filepath=str(SOURCE),use_scripts=False,load_ui=False)
 assert not bpy.data.is_dirty and sha(SOURCE)==q['immediate_parent_sha256'];r=dict(result='SPLIT_NORMAL_STUDY_RESTORED',pid=os.getpid(),source_sha256=sha(SOURCE),source_unchanged=True,proof=proof,records=records,images=images,native_accepted=False);(H/f'study{degrees}.json').write_text(json.dumps(r,indent=2)+'\n');return r
