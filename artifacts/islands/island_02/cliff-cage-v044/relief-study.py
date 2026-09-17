"""Compare quieter erosion on the proven temporary layer-aligned mesh."""
from pathlib import Path
import bpy,numpy as np,json,runpy,hashlib,math,os
from mathutils import Vector
H=Path(__file__).parent;S=H.with_name('cliff-cage-v043');SOURCE=S/'DriftwoodCove_CliffCage.blend'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def run():
 assert Path(bpy.data.filepath).resolve()==SOURCE.resolve() and not bpy.data.is_dirty;assert sha(SOURCE)=='b62edd9051fdf3b68a15ebedb0caf1fb0841a586820dac3e44a273ccb2886812'
 q=json.loads((S/'config.json').read_text());field=runpy.run_path(str(H/'quieter-field.py'));records=[];images=[]
 try:
  for sector in ('04','05'):
   name='SM_Island02_Sector_'+sector;d=np.load(S/(name+'.npz'));study=np.load(H/('remesh-'+name+'.npz'));v=study['vertices'].copy();f=study['triangles'];oldv=d['blender_vertices_m'];oldf=d['triangles'];parents=study['new_vertex_source_faces'];w=study['new_vertex_barycentric'];old=np.einsum('ij,ijk->ik',w,oldv[oldf[parents]]);back=np.einsum('ij,ijk->ik',w,d['refinement42_backing_vertices'][oldf[parents]]);new=v[len(oldv):].astype(float);back[:,1:]=new[:,1:];desired=back[:,0]+field['field'](q,back,'weathered');poly=oldv[study['boundary_vertices']][:,[1,2]].astype(float);points=new[:,[1,2]];distance=np.full(len(points),np.inf)
   for a,b in zip(poly,np.roll(poly,-1,axis=0)):
    edge=b-a;t=np.clip(((points-a)*edge).sum(1)/(edge@edge),0,1);distance=np.minimum(distance,np.linalg.norm(points-a-t[:,None]*edge,axis=1))
   blend=field['smooth'](.02,.7,distance);new[:,0]=old[:,0]+(desired-old[:,0])*blend;v[len(oldv):]=new.astype(np.float32);nf=study['new_faces'];xyz=v[nf].astype(float);normals=np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]);areas=np.linalg.norm(normals,axis=1);normals/=areas[:,None];mask=np.zeros(len(oldf),bool);mask[study['selected_old_faces']]=True;targets=np.concatenate([d['corner_normals_blender'][~mask],np.repeat(normals[:,None,:],3,axis=1)]);mesh=bpy.data.meshes.new(name+'_QuietRelief');mesh.from_pydata(v.tolist(),[],f.tolist());mesh.update();mesh.normals_split_custom_set(targets.reshape(-1,3).tolist());bpy.data.objects[name].data=mesh
   data={k:study[k] for k in study.files};data['vertices']=v;np.savez_compressed(H/('quiet-'+name+'.npz'),**data);records.append(dict(name=name,old_vertices_exact=bool(np.array_equal(v[:len(oldv)],oldv)),topology_exact_remesh=True,minimum_new_area_m2=float(areas.min()/2),maximum_change_from_remesh_m=float(abs(v[:,0]-study['vertices'][:,0]).max())))
  scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=24;scene.cycles.use_denoising=True;scene.render.threads_mode='FIXED';scene.render.threads=8;scene.render.resolution_x=1120;scene.render.resolution_y=788;scene.render.resolution_percentage=100;scene.view_settings.view_transform='AgX'
  for o in bpy.data.objects:
   if o.name.startswith('Island02_Tree_'):o.hide_render=True
  mat=bpy.data.materials.new('QuietClay');mat.use_nodes=True;bs=mat.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=(.42,.40,.36,1);bs.inputs['Roughness'].default_value=.9;bpy.context.view_layer.material_override=mat;world=bpy.data.worlds.new('QuietWorld');world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Color'].default_value=(.45,.5,.6,1);world.node_tree.nodes['Background'].inputs['Strength'].default_value=.5;scene.world=world
  light=bpy.data.lights.new('QuietSun','SUN');light.energy=3;light.angle=math.radians(3);sun=bpy.data.objects.new(light.name,light);scene.collection.objects.link(sun);sun.rotation_euler=Vector((35,-55,-85)).to_track_quat('-Z','Y').to_euler();data=bpy.data.cameras.new('QuietCamera');camera=bpy.data.objects.new(data.name,data);scene.collection.objects.link(camera);scene.camera=camera;data.lens=40;data.clip_end=3000
  for view,pos,aim in [('detail',(30,-174,10),(55,-189,21)),('context',(0,-160,9),(49,-194,19))]:
   target=H/f'quiet-{view}.png';assert not target.exists();camera.location=pos;camera.rotation_euler=(Vector(aim)-camera.location).to_track_quat('-Z','Y').to_euler();scene.render.filepath=str(target);bpy.ops.render.render(write_still=True);images.append(dict(path=str(target),sha256=sha(target)))
 finally:bpy.ops.wm.open_mainfile(filepath=str(SOURCE),use_scripts=False,load_ui=False)
 assert not bpy.data.is_dirty;r=dict(result='QUIETER_RELIEF_STUDY_RESTORED',records=records,images=images,source_unchanged=True,source_sha256=sha(SOURCE),native_accepted=False);(H/'quiet-study.json').write_text(json.dumps(r,indent=2)+'\n');return r
