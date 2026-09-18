"""A versioned shallow-beach profile authored only through official Blender MCP."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,os,runpy,gzip,math
H=Path(__file__).parent;P=H.with_name('beach-polish-v001');SOURCE=P/'DriftwoodCove_BeachPolish.blend'
BASE='3d910242afd728a59340abe3aabd75f9feb82004a210b8c53d6b94a3ce87c6f8'
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def array(c,k,n=1,dtype=np.float32):
 a=np.empty(len(c)*n,dtype);c.foreach_get(k,a);return a.reshape(-1,n) if n>1 else a
def inspect():
 assert sha(SOURCE)==BASE;bpy.ops.wm.open_mainfile(filepath=str(SOURCE),use_scripts=False,load_ui=False)
 o=bpy.data.objects['SM_Island02_Continuous69'];m=o.data;d=np.load(P/'terrain-before.npz');assert not o.modifiers and m.users==1
 assert np.array_equal(array(m.vertices,'co',3),d['vertices']) and np.array_equal(array(m.loops,'vertex_index',dtype=np.int32).reshape(-1,3),d['faces']) and np.array_equal(array(m.polygons,'material_index',dtype=np.int32),d['materials'])
 normal=np.load(P/'normal-proposal.npz');assert np.array_equal(array(m.corner_normals,'vector',3),normal['corner_normals'])
 from mathutils import Vector
 near=[]
 for other in bpy.context.scene.objects:
  if other.type!='MESH' or other==o:continue
  pts=np.array([other.matrix_world@Vector(x) for x in other.bound_box]);lo=pts.min(0);hi=pts.max(0)
  if lo[0]<65 and hi[0]>-65 and lo[1]<-195 and hi[1]>-260 and lo[2]<0 and hi[2]>-5:near.append(dict(name=other.name,minimum=lo.tolist(),maximum=hi.tolist()))
 r=dict(result='BEACH_PROFILE1_CURRENT_SOURCE_INSPECTED',pid=os.getpid(),source=str(SOURCE),sha256=BASE,objects=len(bpy.context.scene.objects),terrain_vertices=len(m.vertices),terrain_triangles=len(m.polygons),positions_faces_materials_match_previous_survey=True,prior_normals_exact=True,underwater_nearby_objects=near,clean=not bpy.data.is_dirty,whole_goal_accepted=False)
 (H/'inspection.json').write_text(json.dumps(r,indent=2)+'\n');return r

def write(name,value):
 (H/name).write_text(json.dumps(value,indent=2)+'\n')

def others():return runpy.run_path(str(P/'source.py'))['other_objects']()

def author():
 assert Path(bpy.data.filepath).resolve()==SOURCE.resolve() and not bpy.data.is_dirty and sha(SOURCE)==BASE
 cfg=json.loads((H/'profile-config.json').read_text());target=H/cfg['target_blend'];assert not target.exists()
 proposal=json.loads((H/'proposal-review.json').read_text());assert sha(H/'proposal.npz')==proposal['proposal_sha256']
 baseline=json.loads((H.parents[3]/'gates/mcp/aaa11-beach-profile-source-1/protected-before.json').read_text());assert len(baseline['rows'])==274
 before=others();assert len(before)==6447;(H/'objects-before.json.gz').write_bytes(gzip.compress(json.dumps(before).encode()))
 o=bpy.data.objects['SM_Island02_Continuous69'];old=o.data;d=np.load(P/'terrain-before.npz');v=d['vertices'];f=d['faces'];mat=d['materials'];assert np.array_equal(array(old.vertices,'co',3),v)
 p=np.load(H/'proposal.npz');new=p['vertices'];changed=p['changed_vertices'];affected=p['affected_faces'];beach=np.isin(mat,cfg['material_slots'])
 protected=np.unique(f[~beach]);assert np.array_equal(new[protected],v[protected]) and np.array_equal(new[:,0:2],v[:,0:2])
 assert np.array_equal(new[v[:,2]>=0],v[v[:,2]>=0]) and np.array_equal(new[v[:,2]<=-cfg['deep_fixed_m']],v[v[:,2]<=-cfg['deep_fixed_m']])
 raw=array(old.attributes['custom_normal'].data,'vector',3);original=array(old.corner_normals,'vector',3)
 # Smooth the modified faces and their beach-only one-ring. All other corners stay exact.
 adjacent=np.unique(f[affected]);chosen=beach&np.any(np.isin(f,adjacent),axis=1)
 faces=f[beach];pts=new[faces].astype(float);fn=np.cross(pts[:,1]-pts[:,0],pts[:,2]-pts[:,0]);fn/=np.maximum(np.linalg.norm(fn,axis=1)[:,None],1e-20);acc=np.zeros_like(v,dtype=float)
 for c in range(3):
  a=pts[:,(c+1)%3]-pts[:,c];b=pts[:,(c+2)%3]-pts[:,c];angle=np.arctan2(np.linalg.norm(np.cross(a,b),axis=1),np.einsum('ij,ij->i',a,b));np.add.at(acc,faces[:,c],fn*angle[:,None])
 acc/=np.maximum(np.linalg.norm(acc,axis=1)[:,None],1e-20);pp=new[f[chosen]].astype(float);face=np.cross(pp[:,1]-pp[:,0],pp[:,2]-pp[:,0]);face/=np.maximum(np.linalg.norm(face,axis=1)[:,None],1e-20)
 desired=acc[f[chosen]];dot=np.clip(np.einsum('fci,fi->fc',desired,face),-1,1);cap=math.radians(cfg['normal_cap_degrees']);tangent=desired-face[:,None,:]*dot[:,:,None];tangent/=np.maximum(np.linalg.norm(tangent,axis=2)[:,:,None],1e-20)
 desired=np.where((np.arccos(dot)>cap)[:,:,None],face[:,None,:]*math.cos(cap)+tangent*math.sin(cap),desired)
 nr=raw.reshape(-1,3,3).copy();nr[chosen]=desired.astype(np.float32);mesh=old.copy();mesh.name=cfg['target_mesh'];o.data=mesh;mesh.vertices.foreach_set('co',new.reshape(-1));mesh.attributes['custom_normal'].data.foreach_set('vector',nr.reshape(-1));mesh.update()
 actual=array(mesh.corner_normals,'vector',3);fixed=np.repeat(~chosen,3);assert np.array_equal(actual[fixed],original[fixed]),'Unaffected corner normals changed'
 assert np.array_equal(array(mesh.vertices,'co',3),new) and np.array_equal(array(mesh.loops,'vertex_index',dtype=np.int32).reshape(-1,3),f) and np.array_equal(array(mesh.polygons,'material_index',dtype=np.int32),mat)
 uvs={layer.name:array(layer.data,'uv',2) for layer in old.uv_layers}
 for layer in mesh.uv_layers:assert np.array_equal(array(layer.data,'uv',2),uvs[layer.name])
 assert others()==before
 np.savez_compressed(H/'normal-proposal.npz',changed_faces=np.flatnonzero(chosen),corner_normals=actual,raw_custom_normals=array(mesh.attributes['custom_normal'].data,'vector',3))
 report=dict(result='BEACH_PROFILE2_AUTHORED',pid=os.getpid(),source_parent_sha256=BASE,proposal_sha256=proposal['proposal_sha256'],changed_vertices=len(changed),changed_faces=len(affected),normal_faces=int(chosen.sum()),dry_deep_rock_ground_vertices_exact=True,all_xy_topology_materials_uv_exact=True,unaffected_corner_normals_byte_exact=True,all_other_6447_objects_exact=True,config=cfg,whole_goal_accepted=False)
 write('author-proof.json',report);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,check_existing=False);bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False)
 mesh=bpy.data.objects['SM_Island02_Continuous69'].data;assert others()==before and np.array_equal(array(mesh.vertices,'co',3),new) and np.array_equal(array(mesh.corner_normals,'vector',3),actual) and np.array_equal(array(mesh.loops,'vertex_index',dtype=np.int32).reshape(-1,3),f) and np.array_equal(array(mesh.polygons,'material_index',dtype=np.int32),mat)
 for layer in mesh.uv_layers:assert np.array_equal(array(layer.data,'uv',2),uvs[layer.name])
 report.update(result='BEACH_PROFILE2_SOURCE_SAVED_REOPENED',source=str(target),sha256=sha(target),objects=len(bpy.context.scene.objects),clean=not bpy.data.is_dirty);write('source-manifest.json',report);return report

def survey():
 from mathutils import Vector
 from mathutils.bvhtree import BVHTree
 cfg=json.loads((H/'profile-config.json').read_text());target=H/cfg['target_blend'];m=json.loads((H/'source-manifest.json').read_text());assert sha(target)==m['sha256'] and Path(bpy.data.filepath).resolve()==target.resolve() and not bpy.data.is_dirty
 d=np.load(P/'terrain-before.npz');p=np.load(H/'proposal.npz');f=d['faces'];mat=d['materials'];old=BVHTree.FromPolygons(d['vertices'].tolist(),f.tolist(),all_triangles=True);new=BVHTree.FromObject(bpy.data.objects['SM_Island02_Continuous69'],bpy.context.evaluated_depsgraph_get())
 def cast(tree,x,y):
  co,n,i,dist=tree.ray_cast(Vector((float(x),-float(y),5)),Vector((0,0,-1)),60)
  return dict(height=float(co.z) if co is not None else None,normal_z=float(n.z) if n is not None else None,material=int(mat[i]) if co is not None else None,face=i)
 sections=[]
 for x in [-45,-35,-25,-15,-7,0,7,15,25,35,45]:
  sections.append(dict(x=x,samples=[dict(y=float(y),before=cast(old,x,y),after=cast(new,x,y)) for y in np.arange(175,246.01,.25)]))
 dense=[];boundary=[]
 for x in np.arange(-62,62.01,.5):
  for y in np.arange(195,247.01,.5):
   a=cast(old,x,y);b=cast(new,x,y);assert (a['height'] is None)==(b['height'] is None)
   if a['height'] is None:continue
   delta=b['height']-a['height'];assert delta>=-1e-4
   if (a['height']<=-5 or a['height']>=0) and abs(delta)>=1e-4:boundary.append([float(x),float(y),a['height'],b['height'],a['face'],b['face']])
   dense.append([float(x),float(y),a['height'],b['height'],a['normal_z'],b['normal_z']])
 # Exact actual deck/float envelope, with neighbouring water berth and fixed route controls.
 contacts=[]
 for x in np.arange(-8,8.01,.5):
  for y in np.arange(195,226.01,.5):
   a=cast(old,x,y);b=cast(new,x,y);assert a['height'] is not None
   contacts.append([float(x),float(y),b['height'],b['height']-a['height']])
 routes=[]
 for y in [-400,-350,-300,-250,-200,-150,-100,-50,0,30,45,60,75,90,105,125,145,165,185]:
  a=cast(old,0,y);b=cast(new,0,y);assert a['height']==b['height']
  if b['height'] is not None:assert b['height']<=-6
  routes.append(dict(y=y,source=b))
 np.savez_compressed(H/'survey-arrays.npz',dense=np.asarray(dense),jetty_berth=np.asarray(contacts));write('shore-survey.json',dict(sections=sections,routes=routes,boundary_samples=boundary))
 r=dict(result='BEACH_PROFILE2_SOURCE_SURFACES_MEASURED',source_sha256=m['sha256'],section_rays=sum(len(s['samples']) for s in sections),dense_paired_rays=len(dense),jetty_berth_paired_rays=len(contacts),jetty_berth_depth_min_m=float(-np.asarray(contacts)[:,2].max()),jetty_berth_maximum_height_delta_m=float(np.max(np.abs(np.asarray(contacts)[:,3]))),maximum_sampled_lift_m=float(np.max(np.asarray(dense)[:,3]-np.asarray(dense)[:,2])),dry_deep_boundary_changed_samples=len(boundary),dry_deep_boundary_maximum_delta_m=max([abs(row[3]-row[2]) for row in boundary] or [0]),route_controls_exact=True,scope='Actual Blender BVH casts from Z5 to-55. Fixed vertices do not imply exact mixed-triangle waterline or boundary surfaces. Measurements require review; native collision and visual review remain.');write('survey-manifest.json',r);return r

def export():
 cfg=json.loads((H/'profile-config.json').read_text());target=H/cfg['target_blend'];manifest=json.loads((H/'source-manifest.json').read_text());assert sha(target)==manifest['sha256'] and Path(bpy.data.filepath).resolve()==target.resolve() and not bpy.data.is_dirty
 o=bpy.data.objects['SM_Island02_Continuous69'];m=o.data;v=array(m.vertices,'co',3);f=array(m.loops,'vertex_index',dtype=np.int32).reshape(-1,3);cn=array(m.corner_normals,'vector',3).reshape(-1,3,3);mat=array(m.polygons,'material_index',dtype=np.int32);uv=array(m.uv_layers.active.data,'uv',2).reshape(-1,3,2)
 np.savez_compressed(H/'native-expectations.npz',vertices_cm=v*np.array([100,-100,100],np.float32),triangles=f,normals=cn*np.array([1,-1,1],np.float32),material_indices=mat,corner_uv=uv)
 name=cfg['target_mesh'];path=H/(name+'.fbx');assert not path.exists();o.name=name;bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
 try:bpy.ops.export_scene.fbx(filepath=str(path),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=True,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=True,path_mode='STRIP',embed_textures=False)
 finally:bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False)
 assert sha(target)==manifest['sha256'] and not bpy.data.is_dirty
 r=dict(result='BEACH_PROFILE2_SAVED_SOURCE_EXPORTED',source=str(target),source_sha256=manifest['sha256'],fbx=str(path),fbx_sha256=sha(path),fbx_bytes=path.stat().st_size,mesh=name,vertices=len(v),triangles=len(f),section_triangles={str(i):int((mat==i).sum()) for i in sorted(set(mat))},material_slots=[x.name for x in bpy.data.objects['SM_Island02_Continuous69'].data.materials],expectations_sha256=sha(H/'native-expectations.npz'),native_accepted=False);write('export-manifest.json',r);return r
