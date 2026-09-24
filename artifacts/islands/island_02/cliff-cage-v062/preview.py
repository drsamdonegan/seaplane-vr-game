"""Temporary62 clay and actual-root review; always restore saved61."""
from pathlib import Path
import bpy,numpy as np,json,runpy,hashlib,math,os,traceback
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;S=H.with_name('cliff-cage-v061');SOURCE=S/'DriftwoodCove_CliffCage.blend'
def sha(p):
 with p.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
def write(name,r):(H/name).write_text(json.dumps(r,indent=2)+'\n')
def unit(a):return a/np.linalg.norm(a,axis=-1)[...,None]
def run(prefix='grid2',baseline=False):
 q=json.loads((H/'config.json').read_text());screen=json.loads((H/(prefix+'-geometry.json')).read_text())
 assert screen['records'] and all(not r['bad_source_faces'] and not r['collapsed_native_faces'] for r in screen['records'])
 label_prefix='baseline61' if baseline else prefix
 prefix_result='BASELINE61' if baseline else ('SOURCE62_STUDY' if not screen['proper_intersections'] else 'REJECTED62_VISUAL_STUDY_ONLY')
 assert Path(bpy.data.filepath).resolve()==SOURCE.resolve() and not bpy.data.is_dirty and sha(SOURCE)==q['source_sha256']
 result=dict(result='INTERPOLATION62_PREVIEW_RUNNING',pid=os.getpid(),source_sha256=sha(SOURCE),records=[],roots=[],images=[])
 try:
  for sector in ([] if baseline else ['04','05']):
   name='SM_Island02_Sector_'+sector;d=np.load(S/(name+'.npz'));s=np.load(H/(prefix+'-'+name+'.npz'));v=s['vertices'];f=s['triangles'];parents=s['source_faces'] if 'source_faces' in s else np.arange(len(f));bary=s['source_barycentric'] if 'source_barycentric' in s else np.broadcast_to(np.eye(3,dtype=np.float32),(len(f),3,3));wall0=np.zeros(len(d['triangles']),bool);wall0[d['deliberately_smooth_normal_faces']]=True;wall=wall0[parents];changed=np.any(v!=s['reference_vertices'],axis=1);affected=np.any(changed[f],axis=1);xyz=v[f].astype(float);gn=unit(np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]));uv=np.einsum('fij,fjk->fik',bary,d['uv'][parents]).astype(np.float32);wanted=unit(np.einsum('fij,fjk->fik',bary,d['corner_normals_blender'][parents]).astype(float)).astype(np.float32)
   normals,proof=runpy.run_path(str(H.with_name('cliff-cage-v052')/'bounded-normals.py'))['compute'](v,f[wall],limit=14.,edge_limit=26.);wanted[wall]=normals
   smooth=np.array([p.use_smooth for p in bpy.data.objects[name].data.polygons])[parents].copy();smooth[wall]=True;flat=~smooth;wanted[flat]=gn[flat,None,:];wanted[affected&~wall]=gn[affected&~wall,None,:]
   o=bpy.data.objects[name];prior=o.data;mesh=bpy.data.meshes.new(name+'_Study62');mesh.from_pydata(v.tolist(),[],f.tolist());mesh.update()
   for material in prior.materials:mesh.materials.append(material)
   mesh.uv_layers.new(name=prior.uv_layers.active.name).data.foreach_set('uv',uv.ravel());mesh.polygons.foreach_set('material_index',d['roles'][parents]);mesh.polygons.foreach_set('use_smooth',smooth);attr=mesh.attributes.new('custom_normal','FLOAT_VECTOR','CORNER');attr.data.foreach_set('vector',unit(wanted.astype(float)).astype(np.float32).ravel());mesh.update();o.data=mesh
   cn=np.empty(len(f)*9,np.float32);mesh.corner_normals.foreach_get('vector',cn);cn=cn.reshape(-1,3,3);error=np.degrees(np.arccos(np.clip(np.einsum('ijk,ijk->ij',unit(cn.astype(float)),unit(wanted.astype(float))),-1,1)));assert error.max()<.1
   np.savez_compressed(H/(label_prefix+'-shaded-'+name+'.npz'),vertices=v,triangles=f,uv=uv,source_faces=parents,intended_corner_normals=wanted,corner_normals=cn,use_smooth=smooth,normal_smooth_faces=np.flatnonzero(wall),normal_flat_faces=np.flatnonzero(flat))
   result['records'].append(dict(name=name,vertices=len(v),triangles=len(f),changed_vertices=int(changed.sum()),changed_faces=int(affected.sum()),normal_encoding_max_degrees=float(error.max()),normal_fan=proof));write(label_prefix+'-preview-progress.json',dict(pid=os.getpid(),stage='shading',records=result['records']))
  bpy.context.view_layer.update();trees=[(o.name,BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get())) for o in bpy.data.objects if o.name.startswith('SM_Island02_')]
  def ground(x,y):
   hits=[]
   for name,tree in trees:
    p,n,f,d=tree.ray_cast(Vector((x,-y,110)),Vector((0,0,-1)),150)
    if p is not None:hits.append((p.z,n.z,name))
   return max(hits) if hits else None
  plants=json.loads((H.with_name('canopy-v026')/'manifest.json').read_text());cp=json.loads((H.with_name('canopy-v026')/'authoring-config.json').read_text())['distribution']
  for row in plants['placements']:
   o=bpy.data.objects['Island02_Tree_%04d'%row['id']];loc=np.array(o.location)*[1,-1,1];assert np.max(abs(loc-row['location_m']))<.0001;x,y,z=loc;hit=ground(x,y);feet=[ground(x+a,y+b) for a,b in ((.3,0),(-.3,0),(0,.3),(0,-.3))];relief=max(t[0] for t in feet)-min(t[0] for t in feet) if all(feet) else None;good=bool(hit and all(feet) and hit[0]>=cp['minimum_height_m'] and hit[1]>=cp['minimum_normal_z'] and abs(hit[0]-row['ground_z_m'])<.0001 and relief<=cp['maximum_root_relief_m']);result['roots'].append(dict(id=row['id'],hit=hit,root_relief_m=relief,passed=good))
  result['failed_roots']=[r for r in result['roots'] if not r['passed']];result['root_count']=len(result['roots']);write(label_prefix+'-preview-roots.json',dict(roots=result['roots'],failed=result['failed_roots']));assert result['root_count']==822 and not result['failed_roots']
  scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=24;scene.cycles.use_denoising=True;scene.render.threads_mode='FIXED';scene.render.threads=8;scene.render.resolution_x=1120;scene.render.resolution_y=788;scene.render.resolution_percentage=100;scene.view_settings.view_transform='AgX'
  for o in bpy.data.objects:
   if o.name.startswith('Island02_Tree_'):o.hide_render=True
  mat=bpy.data.materials.new('AdaptiveStudyClay');mat.use_nodes=True;bs=mat.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=(.42,.4,.36,1);bs.inputs['Roughness'].default_value=.9;bpy.context.view_layer.material_override=mat;world=bpy.data.worlds.new('AdaptiveStudyWorld');world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Color'].default_value=(.45,.5,.6,1);world.node_tree.nodes['Background'].inputs['Strength'].default_value=.5;scene.world=world
  light=bpy.data.lights.new('AdaptiveStudySun','SUN');light.energy=3;light.angle=math.radians(3);sun=bpy.data.objects.new(light.name,light);scene.collection.objects.link(sun);sun.rotation_euler=Vector((35,-55,-85)).to_track_quat('-Z','Y').to_euler();data=bpy.data.cameras.new('AdaptiveStudyCamera');camera=bpy.data.objects.new(data.name,data);scene.collection.objects.link(camera);scene.camera=camera;data.lens=40;data.clip_end=3000
  for label,pos,aim in [('right',(28,-195,12),(46,-211,21)),('context',(0,-160,9),(49,-194,19)),('foot',(28,-180,3.5),(49,-193,7)),('wide',(0,-113,3.2),(0,-232,27))]:
   target=H/(label_prefix+'-'+label+'.png');assert not target.exists();camera.location=pos;camera.rotation_euler=(Vector(aim)-camera.location).to_track_quat('-Z','Y').to_euler();scene.render.filepath=str(target);bpy.ops.render.render(write_still=True);result['images'].append(dict(path=str(target),sha256=sha(target)));write(label_prefix+'-preview-progress.json',dict(pid=os.getpid(),stage='render',images=result['images']))
  result['result']=prefix_result+'_SHADED_ROOTS_PREVIEW';result['proper_intersection_count']=None if baseline else len(screen['proper_intersections']);result['render_only']=True
 except Exception:result['result']='INTERPOLATION62_PREVIEW_ERROR';result['error']=traceback.format_exc();raise
 finally:
  bpy.ops.wm.open_mainfile(filepath=str(SOURCE),use_scripts=False,load_ui=False);result['source61_restored_clean']=not bpy.data.is_dirty;result['native_accepted']=False;assert sha(SOURCE)==q['source_sha256'];write(label_prefix+'-preview-review.json',result)
 return {k:v for k,v in result.items() if k!='roots'}
