"""Temporary source52 shading, actual root checks and matched clay views; restore51."""
from pathlib import Path
import bpy,numpy as np,json,runpy,hashlib,math,os,traceback
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;S=H.with_name('cliff-cage-v051');SOURCE=S/'DriftwoodCove_CliffCage.blend'
def sha(p):
 with p.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
def write(name,r):(H/name).write_text(json.dumps(r,indent=2)+'\n')
def unit(a):return a/np.linalg.norm(a,axis=-1)[...,None]
def run():
 q=json.loads((H/'foot-config.json').read_text());screen=json.loads((H/'foot-v2-collision-geometry.json').read_text())
 assert screen['result'] in ['ADAPTIVE52_COLLISION_REFINEMENT_PASS','ADAPTIVE52_COLLISION_REFINEMENT_REJECTED']
 assert Path(bpy.data.filepath).resolve()==SOURCE.resolve() and not bpy.data.is_dirty and sha(SOURCE)==q['immediate_parent_sha256']
 result=dict(result='ADAPTIVE52_PREVIEW_RUNNING',pid=os.getpid(),source_sha256=sha(SOURCE),records=[],roots=[],images=[],geometry_result=screen['result'],source_safe_for_adoption=screen['result']=='ADAPTIVE52_COLLISION_REFINEMENT_PASS',scope='Temporary diagnostic images are permitted for rejected geometry, but do not qualify it for saving or native adoption.')
 try:
  for sector in ['04','05']:
   name='SM_Island02_Sector_'+sector;d=np.load(S/(name+'.npz'));s=np.load(H/('foot-v2-final-'+name+'.npz'));v=s['vertices'];f=s['triangles'];parents=s['source_faces'];bary=s['source_barycentric'];count=int(s['common_cap_face_count']);wall=s['source_wall_faces'][parents];cap=np.arange(len(f))>=len(f)-count
   changed=np.any(v!=s['reference_vertices'],axis=1);affected=np.any(changed[f],axis=1);xyz=v[f].astype(float);gn=unit(np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]));uv=np.einsum('fij,fjk->fik',bary,d['uv'][parents]).astype(np.float32);wanted=unit(np.einsum('fij,fjk->fik',bary,d['corner_normals_blender'][parents]).astype(float)).astype(np.float32)
   # Recompute every changed wall plus its edge-connected normal neighbourhood.
   near=np.zeros(len(v),bool);near[np.unique(f[wall&affected])]=True;selected=wall&np.any(near[f],axis=1)
   normals,proof=runpy.run_path(str(H/'bounded-normals.py'))['compute'](v,f[wall]);wanted[wall]=normals
   original_smooth=np.array([p.use_smooth for p in bpy.data.objects[name].data.polygons]);smooth=original_smooth[parents].copy();smooth[wall]=True;smooth[cap]=False;flat=~smooth;wanted[flat]=gn[flat,None,:]
   # Non-wall faces within the spatial deformation keep truthful geometric normals.
   wanted[affected&~wall]=gn[affected&~wall,None,:]
   o=bpy.data.objects[name];prior=o.data;mesh=bpy.data.meshes.new(name+'_Adaptive52');mesh.from_pydata(v.tolist(),[],f.tolist());mesh.update()
   for material in prior.materials:mesh.materials.append(material)
   mesh.uv_layers.new(name=prior.uv_layers.active.name).data.foreach_set('uv',uv.ravel());mesh.polygons.foreach_set('material_index',d['roles'][parents]);mesh.polygons.foreach_set('use_smooth',smooth)
   attr=mesh.attributes.new('custom_normal','FLOAT_VECTOR','CORNER');attr.data.foreach_set('vector',unit(wanted.astype(float)).astype(np.float32).ravel());mesh.update();o.data=mesh
   cn=np.empty(len(f)*9,np.float32);mesh.corner_normals.foreach_get('vector',cn);cn=cn.reshape(-1,3,3);error=np.degrees(np.arccos(np.clip(np.einsum('ijk,ijk->ij',unit(cn.astype(float)),unit(wanted.astype(float))),-1,1)));assert error.max()<.1
   np.savez_compressed(H/('foot-v2-shaded-'+name+'.npz'),vertices=v,triangles=f,uv=uv,source_faces=parents,intended_corner_normals=wanted,corner_normals=cn,use_smooth=smooth,normal_smooth_faces=np.flatnonzero(wall),normal_flat_faces=np.flatnonzero(flat&~cap))
   result['records'].append(dict(name=name,vertices=len(v),triangles=len(f),changed_vertices=int(changed.sum()),changed_faces=int(affected.sum()),normal_encoding_max_degrees=float(error.max()),normal_fan=proof))
   write('foot-v2-preview-progress.json',dict(pid=os.getpid(),stage='shading',records=result['records']))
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
  result['failed_roots']=[r for r in result['roots'] if not r['passed']];result['root_count']=len(result['roots']);write('foot-v2-preview-roots.json',dict(roots=result['roots'],failed=result['failed_roots']));assert result['root_count']==822 and not result['failed_roots']
  scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=24;scene.cycles.use_denoising=True;scene.render.threads_mode='FIXED';scene.render.threads=8;scene.render.resolution_x=1120;scene.render.resolution_y=788;scene.render.resolution_percentage=100;scene.view_settings.view_transform='AgX'
  for o in bpy.data.objects:
   if o.name.startswith('Island02_Tree_'):o.hide_render=True
  mat=bpy.data.materials.new('AdaptiveStudyClay');mat.use_nodes=True;bs=mat.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=(.42,.4,.36,1);bs.inputs['Roughness'].default_value=.9;bpy.context.view_layer.material_override=mat;world=bpy.data.worlds.new('AdaptiveStudyWorld');world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Color'].default_value=(.45,.5,.6,1);world.node_tree.nodes['Background'].inputs['Strength'].default_value=.5;scene.world=world
  light=bpy.data.lights.new('AdaptiveStudySun','SUN');light.energy=3;light.angle=math.radians(3);sun=bpy.data.objects.new(light.name,light);scene.collection.objects.link(sun);sun.rotation_euler=Vector((35,-55,-85)).to_track_quat('-Z','Y').to_euler();data=bpy.data.cameras.new('AdaptiveStudyCamera');camera=bpy.data.objects.new(data.name,data);scene.collection.objects.link(camera);scene.camera=camera;data.lens=40;data.clip_end=3000
  for label,pos,aim in [('detail',(30,-174,10),(55,-189,21)),('context',(0,-160,9),(49,-194,19)),('foot',(28,-180,3.5),(49,-193,7))]:
   target=H/('foot-v2-'+label+'.png');assert not target.exists();camera.location=pos;camera.rotation_euler=(Vector(aim)-camera.location).to_track_quat('-Z','Y').to_euler();scene.render.filepath=str(target);bpy.ops.render.render(write_still=True);result['images'].append(dict(path=str(target),sha256=sha(target)));write('foot-v2-preview-progress.json',dict(pid=os.getpid(),stage='render',images=result['images']))
  result['result']='ADAPTIVE52_SHADED_ROOTS_PREVIEW_PASS' if result['source_safe_for_adoption'] else 'FOOT52_DIAGNOSTIC_PREVIEW_COMPLETE_GEOMETRY_REJECTED'
 except Exception:result['result']='ADAPTIVE52_PREVIEW_ERROR';result['error']=traceback.format_exc();raise
 finally:
  bpy.ops.wm.open_mainfile(filepath=str(SOURCE),use_scripts=False,load_ui=False);result['source51_restored_clean']=not bpy.data.is_dirty;result['native_accepted']=False;assert sha(SOURCE)==q['immediate_parent_sha256'];write('foot-v2-preview-review.json',result)
 return {k:v for k,v in result.items() if k!='roots'}
