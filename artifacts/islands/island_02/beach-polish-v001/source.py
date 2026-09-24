"""Inspect the accepted shared terrain before a beach-only profile refinement."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,os,gzip,runpy,copy,math
H=Path('C:/Users/User/Desktop/seaplane-vr-game/artifacts/islands/island_02/beach-polish-v001');P=H.with_name('cove-integration-v001')/'DriftwoodCove_CoveIntegration.blend'
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def inspect():
 assert sha(P)=='b750560d41cbcd5cb5bcc47c9210744603e073801ac02af389102cd914566b7d';bpy.ops.wm.open_mainfile(filepath=str(P),use_scripts=False,load_ui=False)
 o=bpy.data.objects['SM_Island02_Continuous69'];m=o.data;assert not o.modifiers
 v=np.empty(len(m.vertices)*3,dtype=np.float32);m.vertices.foreach_get('co',v);v=v.reshape(-1,3)
 count=np.empty(len(m.polygons),dtype=np.int32);m.polygons.foreach_get('loop_total',count);assert np.all(count==3)
 f=np.empty(len(m.loops),dtype=np.int32);m.loops.foreach_get('vertex_index',f);f=f.reshape(-1,3)
 mat=np.empty(len(m.polygons),dtype=np.int32);m.polygons.foreach_get('material_index',mat)
 normals=np.empty(len(m.polygons)*3,dtype=np.float32);m.polygons.foreach_get('normal',normals);normals=normals.reshape(-1,3)
 centres=v[f].mean(axis=1);materials=[]
 for i in sorted(set(mat)):
  mask=mat==i;ids=np.unique(f[mask]);pts=v[ids];near=mask&(centres[:,2]>-2)&(centres[:,2]<3)
  materials.append(dict(index=int(i),material=m.materials[i].name,faces=int(mask.sum()),vertices=len(ids),bounds_m=[pts.min(0).tolist(),pts.max(0).tolist()],near_water_faces=int(near.sum()),near_water_normal_z_quantiles=np.quantile(normals[near,2],[0,.05,.5,.95,1]).tolist() if near.any() else []))
 assert not (H/'terrain-before.npz').exists();np.savez_compressed(H/'terrain-before.npz',vertices=v,faces=f,materials=mat,face_normals=normals)
 r=dict(result='BEACH_POLISH1_SOURCE_INSPECTED',pid=os.getpid(),source=str(P),sha256=sha(P),objects=len(bpy.context.scene.objects),terrain=o.name,mesh=m.name,vertices=len(v),triangles=len(f),matrix=[list(row) for row in o.matrix_world],materials=materials,mesh_archive_sha256=sha(H/'terrain-before.npz'),whole_goal_accepted=False)
 (H/'source-inspection.json').write_text(json.dumps(r,indent=2)+'\n');return r
def survey():
 from mathutils import Vector
 from mathutils.bvhtree import BVHTree
 assert Path(bpy.data.filepath).resolve()==P.resolve() and not bpy.data.is_dirty
 o=bpy.data.objects['SM_Island02_Continuous69'];bv=BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get());rows=[]
 for x in [-45,-35,-25,-15,-7,0,7,15,25,35,45]:
  section=[]
  for y in np.arange(175,246.01,.25):
   co,n,i,d=bv.ray_cast(Vector((x,-float(y),5)),Vector((0,0,-1)),25)
   section.append(dict(y=float(y),height=float(co.z) if co is not None else None,normal_z=float(n.z) if n is not None else None,material=o.data.polygons[i].material_index if co is not None else None,face=i))
  rows.append(dict(x=x,samples=section))
 r=dict(result='BEACH_POLISH1_SHORE_SURVEY',source_sha256=sha(P),sections=rows,coordinate_convention='Local Unreal metres (Blender y negated). Vertical cast from z5 to-20 to sample shore beneath cliff overhangs.')
 (H/'shore-survey.json').write_text(json.dumps(r,indent=2)+'\n');return dict(result=r['result'],rays=sum(len(x['samples']) for x in rows),sections=len(rows))
def normals():
 assert Path(bpy.data.filepath).resolve()==P.resolve() and not bpy.data.is_dirty
 m=bpy.data.objects['SM_Island02_Continuous69'].data;mat=np.empty(len(m.polygons),np.int32);m.polygons.foreach_get('material_index',mat);smooth=np.empty(len(m.polygons),bool);m.polygons.foreach_get('use_smooth',smooth)
 cn=np.empty(len(m.corner_normals)*3,np.float32);m.corner_normals.foreach_get('vector',cn);cn=cn.reshape(-1,3,3)
 fn=np.empty(len(m.polygons)*3,np.float32);m.polygons.foreach_get('normal',fn);fn=fn.reshape(-1,3)
 angle=np.rad2deg(np.arccos(np.clip(np.einsum('fci,fi->fc',cn,fn),-1,1)))
 r=dict(result='BEACH_POLISH1_NORMALS_INSPECTED',custom_normals=m.has_custom_normals,rows=[dict(material=int(i),faces=int((mat==i).sum()),smooth_faces=int(smooth[mat==i].sum()),corner_to_face_degrees=np.quantile(angle[mat==i],[0,.1,.5,.9,1]).tolist()) for i in sorted(set(mat))])
 np.savez_compressed(H/'normals-before.npz',corner_normals=cn,use_smooth=smooth);(H/'normal-inspection.json').write_text(json.dumps(r,indent=2)+'\n');return r
def other_objects():
 sig=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'))['signature'];cache={};rows={}
 for o in bpy.context.scene.objects:
  if o.name=='SM_Island02_Continuous69':continue
  key=o.data.as_pointer() if o.data else 0
  if o.type=='MESH':
   if key not in cache:cache[key]=sig(o)
   row=copy.deepcopy(cache[key]);row['matrix']=[list(r) for r in o.matrix_world]
  else:row=dict(type=o.type,matrix=[list(r) for r in o.matrix_world])
  row['parent']=o.parent.name if o.parent else None;rows[o.name]=row
 return json.loads(json.dumps(rows))
def array(c,k,n=1,dtype=np.float32):
 a=np.empty(len(c)*n,dtype);c.foreach_get(k,a);return a.reshape(-1,n) if n>1 else a
def author_normals():
 assert Path(bpy.data.filepath).resolve()==P.resolve() and not bpy.data.is_dirty
 cfg=json.loads((H/'normal-config.json').read_text());target=H/cfg['target_blend'];assert not target.exists();before=other_objects();assert len(before)==6447
 (H/'objects-before.json.gz').write_bytes(gzip.compress(json.dumps(before).encode()))
 o=bpy.data.objects['SM_Island02_Continuous69'];old=o.data;assert old.users==1;data=np.load(H/'terrain-before.npz');v=data['vertices'];f=data['faces'];mat=data['materials'];fn=data['face_normals'].astype(float);assert np.array_equal(array(old.vertices,'co',3),v)
 raw=array(old.attributes['custom_normal'].data,'vector',3);original_cn=array(old.corner_normals,'vector',3);sand=np.isin(mat,cfg['material_slots']);chosen=sand&(fn[:,2]>cfg['minimum_face_normal_z']);faces=f[chosen];p=v[faces].astype(float);acc=np.zeros_like(v,dtype=float)
 for corner in range(3):
  a=p[:,(corner+1)%3]-p[:,corner];b=p[:,(corner+2)%3]-p[:,corner];angle=np.arctan2(np.linalg.norm(np.cross(a,b),axis=1),np.einsum('ij,ij->i',a,b));np.add.at(acc,faces[:,corner],fn[chosen]*angle[:,None])
 acc/=np.maximum(np.linalg.norm(acc,axis=1)[:,None],1e-20);target_cn=acc[faces];normal=fn[chosen,None,:];dot=np.clip(np.einsum('fci,fi->fc',target_cn,fn[chosen]),-1,1);angles=np.arccos(dot);maximum=math.radians(cfg['maximum_corner_deviation_degrees']);tangent=target_cn-normal*dot[:,:,None];tangent/=np.maximum(np.linalg.norm(tangent,axis=2)[:,:,None],1e-20);limited=normal*np.cos(maximum)+tangent*np.sin(maximum);target_cn=np.where((angles>maximum)[:,:,None],limited,target_cn);desired=raw.reshape(-1,3,3).copy();desired[chosen]=target_cn.astype(np.float32)
 mesh=old.copy();mesh.name=cfg['target_mesh'];o.data=mesh;mesh.attributes['custom_normal'].data.foreach_set('vector',desired.reshape(-1));mesh.update();actual=array(mesh.corner_normals,'vector',3);protected=np.repeat(~chosen,3);assert np.array_equal(actual[protected],original_cn[protected]),'Protected cliff/ground/corner shading must remain byte-exact';assert np.array_equal(array(mesh.vertices,'co',3),v);assert np.array_equal(array(mesh.loops,'vertex_index',dtype=np.int32).reshape(-1,3),f);assert np.array_equal(array(mesh.polygons,'material_index',dtype=np.int32),mat)
 for a,b in zip(old.uv_layers,mesh.uv_layers):assert a.name==b.name and np.array_equal(array(a.data,'uv',2),array(b.data,'uv',2))
 assert other_objects()==before
 change=np.rad2deg(np.arccos(np.clip(np.einsum('ij,ij->i',actual,original_cn),-1,1)));np.savez_compressed(H/'normal-proposal.npz',changed_faces=np.flatnonzero(chosen),corner_normals=actual,raw_custom_normals=array(mesh.attributes['custom_normal'].data,'vector',3))
 report=dict(result='BEACH_POLISH1_NORMALS_AUTHORED',pid=os.getpid(),changed_eligible_faces=int(chosen.sum()),corners_changed_over_point1_degrees=int((change>.1).sum()),normal_change_quantiles=np.quantile(change[~protected],[0,.5,.9,.99,1]).tolist(),every_vertex_triangle_material_uv_exact=True,protected_corner_normals_byte_exact=True,all_other_6447_objects_exact=True,source_parent_sha256=sha(P),config=cfg,whole_goal_accepted=False)
 (H/'normal-author-proof.json').write_text(json.dumps(report,indent=2)+'\n');bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,check_existing=False);bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False)
 assert other_objects()==before;mesh=bpy.data.objects['SM_Island02_Continuous69'].data;assert np.array_equal(array(mesh.corner_normals,'vector',3),actual);assert np.array_equal(array(mesh.vertices,'co',3),v);assert np.array_equal(array(mesh.loops,'vertex_index',dtype=np.int32).reshape(-1,3),f)
 report.update(result='BEACH_POLISH1_SOURCE_SAVED_REOPENED',source=str(target),sha256=sha(target),objects=len(bpy.context.scene.objects));(H/'source-manifest.json').write_text(json.dumps(report,indent=2)+'\n');return report
def export():
 cfg=json.loads((H/'normal-config.json').read_text());target=H/cfg['target_blend'];manifest=json.loads((H/'source-manifest.json').read_text());assert sha(target)==manifest['sha256'] and Path(bpy.data.filepath).resolve()==target.resolve() and not bpy.data.is_dirty
 o=bpy.data.objects['SM_Island02_Continuous69'];m=o.data;v=array(m.vertices,'co',3);f=array(m.loops,'vertex_index',dtype=np.int32).reshape(-1,3);cn=array(m.corner_normals,'vector',3).reshape(-1,3,3);mat=array(m.polygons,'material_index',dtype=np.int32);uv=array(m.uv_layers.active.data,'uv',2).reshape(-1,3,2)
 np.savez_compressed(H/'native-expectations.npz',vertices_cm=v*np.array([100,-100,100],np.float32),triangles=f,normals=cn*np.array([1,-1,1],np.float32),material_indices=mat,corner_uv=uv)
 name=cfg['target_mesh'];path=H/(name+'.fbx');assert not path.exists();o.name=name;bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
 try:
  bpy.ops.export_scene.fbx(filepath=str(path),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=True,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=True,path_mode='STRIP',embed_textures=False)
 finally:bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False)
 assert sha(target)==manifest['sha256'] and not bpy.data.is_dirty
 r=dict(result='BEACH_POLISH1_SAVED_SOURCE_EXPORTED',source=str(target),source_sha256=manifest['sha256'],fbx=str(path),fbx_sha256=sha(path),fbx_bytes=path.stat().st_size,mesh=name,vertices=len(v),triangles=len(f),section_triangles={str(i):int((mat==i).sum()) for i in sorted(set(mat))},material_slots=[x.name for x in bpy.data.objects['SM_Island02_Continuous69'].data.materials],expectations_sha256=sha(H/'native-expectations.npz'),native_accepted=False)
 (H/'export-manifest.json').write_text(json.dumps(r,indent=2)+'\n');return r
def close():
 assert not bpy.data.is_dirty
 bpy.ops.wm.open_mainfile(filepath=str(P),use_scripts=False,load_ui=False);assert sha(P)=='b750560d41cbcd5cb5bcc47c9210744603e073801ac02af389102cd914566b7d';r=dict(result='BEACH_POLISH1_SOURCE_CLOSED',pid=os.getpid(),parent_restored=True,clean=not bpy.data.is_dirty);(H/'source-closed.json').write_text(json.dumps(r,indent=2)+'\n')
 from bl_ext.user_default.mcp import mcp_to_blender_server
 mcp_to_blender_server.stop();return r
