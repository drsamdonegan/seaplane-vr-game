"""Temporary3D surface study on49 topology, with explicit end-cap/root protection."""
from pathlib import Path
import bpy,numpy as np,json,runpy,hashlib,math,os
from mathutils import Vector
from mathutils.kdtree import KDTree
H=Path(__file__).parent;S=H.with_name('cliff-cage-v049');SOURCE=S/'DriftwoodCove_CliffCage.blend'
def sha(p):
 with p.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
def write(name,r):(H/name).write_text(json.dumps(r,indent=2)+'\n')
def unit(a):return a/np.linalg.norm(a,axis=-1)[...,None]
def run():
 q=json.loads((H/'config.json').read_text());assert Path(bpy.data.filepath).resolve()==SOURCE.resolve() and not bpy.data.is_dirty and sha(SOURCE)==q['immediate_parent_sha256'];records=[];images=[];arrays={};field=runpy.run_path(str(H/'surface-field.py'));settings=q['warp50'];fq=json.loads(json.dumps(q));fq['support']['y'][1]=settings['y_high'];fq['support']['z']=[settings['z_low'],settings['z_high']]
 plants=json.loads((H.with_name('canopy-v026')/'manifest.json').read_text())['placements'];root=KDTree(len(plants))
 for i,r in enumerate(plants):root.insert(Vector((r['location_m'][1],r['ground_z_m'],0)),i)
 root.balance();closure=runpy.run_path(str(H/'shared-closure.py'))
 try:
  for si,sector in enumerate(['04','05']):
   name='SM_Island02_Sector_'+sector;d=np.load(S/(name+'.npz'));v=d['blender_vertices_m'];f=d['triangles'];count=int(d['common_cap_face_count']);inner=np.zeros(int(d['original_vertex_count']),bool);inner[np.arange(33640).reshape(145,232)[:,3:132].ravel()]=True;wall=np.all(inner[d['before_triangles']],axis=1)[d['parent_faces']];wall[-count:]=False;extmask=closure['masks'](name,d['before_triangles'])[si];external=extmask[d['parent_faces']];wall[external]=False;allowed_faces=wall.copy();allowed_faces[-count:]=True;eligible=np.zeros(len(v),bool);eligible[np.unique(f[allowed_faces])]=True;eligible[np.unique(f[~allowed_faces])]=False
   ends=np.unique(f[external]);endtree=KDTree(len(ends))
   for i,j in enumerate(ends):endtree.insert(Vector((-float(v[j,1]),float(v[j,2]),0)),i)
   endtree.balance();ids=np.flatnonzero(eligible);points=v[ids].astype(float);rd=np.array([root.find(Vector((-x[1],x[2],0)))[2] for x in points]);ed=np.array([endtree.find(Vector((-x[1],x[2],0)))[2] for x in points]);protect=field['smooth'](settings['root_freeze_radius_m'],settings['root_fade_radius_m'],rd)*field['smooth'](0,settings['external_cap_fade_m'],ed);delta=field['field'](fq,points,'fractured')*settings['strength']*protect*field['smooth'](3.05,4.5,points[:,2]);nv=v.copy();nv[ids,0]=(points[:,0]+delta).astype(np.float32);changed=np.flatnonzero(np.any(nv!=v,axis=1));assert np.array_equal(nv[:,1:],v[:,1:]) and np.array_equal(nv[ends],v[ends]) and np.array_equal(nv[v[:,2]<=3],v[v[:,2]<=3]);assert np.isfinite(nv).all()
   cm=np.zeros(len(v),bool);cm[changed]=True;affected=np.flatnonzero(np.any(cm[f],axis=1));selected=wall&np.any(cm[f],axis=1);adjacent=np.zeros(len(v),bool);adjacent[np.unique(f[selected])]=True;selected=wall&np.any(adjacent[f],axis=1);smoothids=np.flatnonzero(selected);xyz=nv[f].astype(float);cross=np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]);area=np.linalg.norm(cross,axis=1)*.5;assert area.min()>0;gn=unit(cross);wanted=d['corner_normals_blender'].copy();intended,fanproof=runpy.run_path(str(H/'bounded-normals.py'))['compute'](nv,f[wall]);wanted[wall]=intended
   # Only the declared changed neighbourhood receives recomputed smoothing.
   wanted[wall&~selected]=d['corner_normals_blender'][wall&~selected]
   o=bpy.data.objects[name];mesh=o.data.copy();mesh.name=name+'_LowerTransition50';mesh.vertices.foreach_set('co',nv.ravel());mesh.update();smooth=np.array([p.use_smooth for p in mesh.polygons]);smooth[selected]=True;smooth[-count:]=False;mesh.polygons.foreach_set('use_smooth',smooth);flat=np.flatnonzero(~smooth);wanted[flat]=gn[flat,None,:];attr=mesh.attributes.get('custom_normal')
   if attr:mesh.attributes.remove(attr)
   attr=mesh.attributes.new('custom_normal','FLOAT_VECTOR','CORNER');attr.data.foreach_set('vector',unit(wanted.astype(float)).astype(np.float32).ravel());mesh.update();cn=np.empty(len(f)*9,np.float32);mesh.corner_normals.foreach_get('vector',cn);cn=cn.reshape(-1,3,3);error=np.degrees(np.arccos(np.clip(np.einsum('ijk,ijk->ij',unit(cn.astype(float)),unit(wanted.astype(float))),-1,1)));assert error.max()<.1;o.data=mesh
   declared_smooth=np.union1d(d['deliberately_smooth_normal_faces'],smoothids);declared_flat=np.setdiff1d(np.union1d(d['explicit_flat_normal_faces'],flat),declared_smooth);deviation=np.degrees(np.arccos(np.clip(np.einsum('ijk,ik->ij',unit(wanted[declared_smooth].astype(float)),gn[declared_smooth]),-1,1)));assert deviation.max()<25.0001
   np.savez_compressed(H/('warp-'+name+'.npz'),vertices=nv,triangles=f,intended_corner_normals=wanted,corner_normals=cn,modified_vertex_ids=changed,modified_face_ids=affected,normal_smooth_faces=declared_smooth,normal_flat_faces=declared_flat,use_smooth=smooth);arrays[name]=(v,nv,f,count)
   records.append(dict(name=name,modified_vertices=len(changed),modified_faces=len(affected),smoothed_faces=len(smoothids),triangles=len(f),maximum_x_change_m=float(abs(nv[:,0]-v[:,0]).max()),maximum_displacement_from_reference_m=float(np.linalg.norm(nv-d['before_vertices'],axis=1).max()),minimum_triangle_area_m2=float(area.min()),normal_encoding_error_degrees=float(error.max()),fan_proof=fanproof,maximum_declared_face_deviation_degrees=float(deviation.max()),original_yz_exact=True,external_caps_exact=True,all_below3m_exact=True,root_guard_projected_radius_m=[settings['root_freeze_radius_m'],settings['root_fade_radius_m']],root_support_not_yet_qualified=True))
  capmaps=[]
  for ov,nv,f,count in arrays.values():capmaps.append({ov[i].tobytes():nv[i].tobytes() for i in np.unique(f[-count:])})
  assert capmaps[0]==capmaps[1],'Shared cap deformation differs'
  scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=24;scene.cycles.use_denoising=True;scene.render.threads_mode='FIXED';scene.render.threads=8;scene.render.resolution_x=1120;scene.render.resolution_y=788;scene.render.resolution_percentage=100;scene.view_settings.view_transform='AgX'
  for o in bpy.data.objects:
   if o.name.startswith('Island02_Tree_'):o.hide_render=True
  mat=bpy.data.materials.new('LowerStudyClay');mat.use_nodes=True;bs=mat.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=(.42,.4,.36,1);bs.inputs['Roughness'].default_value=.9;bpy.context.view_layer.material_override=mat;world=bpy.data.worlds.new('LowerStudyWorld');world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Color'].default_value=(.45,.5,.6,1);world.node_tree.nodes['Background'].inputs['Strength'].default_value=.5;scene.world=world
  light=bpy.data.lights.new('LowerStudySun','SUN');light.energy=3;light.angle=math.radians(3);sun=bpy.data.objects.new(light.name,light);scene.collection.objects.link(sun);sun.rotation_euler=Vector((35,-55,-85)).to_track_quat('-Z','Y').to_euler();data=bpy.data.cameras.new('LowerStudyCamera');camera=bpy.data.objects.new(data.name,data);scene.collection.objects.link(camera);scene.camera=camera;data.lens=40;data.clip_end=3000
  for label,pos,aim in [('detail',(30,-174,10),(55,-189,21)),('context',(0,-160,9),(49,-194,19)),('foot',(28,-180,3.5),(49,-193,7))]:
   target=H/('warp-'+label+'.png');assert not target.exists();camera.location=pos;camera.rotation_euler=(Vector(aim)-camera.location).to_track_quat('-Z','Y').to_euler();scene.render.filepath=str(target);bpy.ops.render.render(write_still=True);images.append(dict(path=str(target),sha256=sha(target)))
 finally:bpy.ops.wm.open_mainfile(filepath=str(SOURCE),use_scripts=False,load_ui=False)
 assert not bpy.data.is_dirty;r=dict(result='LOWER_TRANSITION50_3D_STUDY_RESTORED',pid=os.getpid(),source_sha256=sha(SOURCE),records=records,images=images,source_unchanged=True,native_accepted=False);write('warp-study.json',r);return r
