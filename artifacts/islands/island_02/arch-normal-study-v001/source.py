"""Bounded normal-only derivative, executed through Blender MCP."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,os,gzip,runpy,math
H=Path(__file__).parent;S=H.with_name('shoreline-form-v001');P=S/'DriftwoodCove_ShorelineForm01.blend'
BASE='58f199118b2657fda7029aaf4df910c53a4c612dd41c836ed5db1bf7ab7b74b5'
TARGET=H/'DriftwoodCove_ArchNormals01.blend'
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def arr(c,k,n=1,dtype=np.float32):
 a=np.empty(len(c)*n,dtype);c.foreach_get(k,a);return a.reshape(-1,n) if n>1 else a
def write(n,r):(H/n).write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8')
def inspect():
 assert not bpy.data.is_dirty;assert sha(P)==BASE;bpy.ops.wm.open_mainfile(filepath=str(P),use_scripts=False,load_ui=False)
 o=bpy.data.objects['SM_Island02_Continuous69'];m=o.data;a=np.load(S/'native-expectations.npz')
 assert list(o.location)==[0,0,0] and list(o.scale)==[1,1,1] and not o.modifiers
 assert np.array_equal(arr(m.vertices,'co',3)*np.array([100,-100,100],np.float32),a['vertices_cm'])
 assert np.array_equal(arr(m.loops,'vertex_index',dtype=np.int32).reshape(-1,3),a['triangles'])
 r=dict(result='ORIGINAL_NORMAL_SOURCE_INSPECTED',pid=os.getpid(),source=str(P),sha256=BASE,objects=len(bpy.context.scene.objects),vertices=len(m.vertices),triangles=len(m.polygons),normal_attribute_domain=m.attributes['custom_normal'].domain,clean=not bpy.data.is_dirty);write('source-inspection.json',r);return r
def protected():
 sig=runpy.run_path(str(H.with_name('beach-scatter-v001')/'source.py'))['mesh_sig'];cache={};rows={}
 for o in bpy.context.scene.objects:
  if o.name=='SM_Island02_Continuous69':continue
  key=o.data.as_pointer() if o.data else 0
  if o.type=='MESH' and key not in cache:cache[key]=sig(o.data)
  rows[o.name]=dict(type=o.type,mesh=cache.get(key),matrix=[list(x) for x in o.matrix_world],parent=o.parent.name if o.parent else None,materials=[x.name if x else None for x in o.data.materials] if o.type=='MESH' else [])
 return rows
def author():
 assert Path(bpy.data.filepath).resolve()==P.resolve() and not bpy.data.is_dirty and sha(P)==BASE and not TARGET.exists()
 o=bpy.data.objects['SM_Island02_Continuous69'];m=o.data;before=protected();assert len(before)==8508
 (H/'protected-source.json.gz').write_bytes(gzip.compress(json.dumps(before).encode(),mtime=0))
 v=arr(m.vertices,'co',3);f=arr(m.loops,'vertex_index',dtype=np.int32).reshape(-1,3);mat=arr(m.polygons,'material_index',dtype=np.int32);original=arr(m.corner_normals,'vector',3).reshape(-1,3,3);raw=arr(m.attributes['custom_normal'].data,'vector',3).reshape(-1,3,3)
 uv={x.name:arr(x.data,'uv',2) for x in m.uv_layers};colors={x.name:arr(x.data,'color',4) for x in m.color_attributes};materials=[x.name for x in m.materials]
 c=v[f].mean(1).astype(float)*[1,-1,1]
 def smooth(t):
  t=np.clip(t,0,1);return t*t*(3-2*t)
 w=smooth((abs(c[:,0])-12)/1)*smooth((20-abs(c[:,0]))/2)*smooth((c[:,1]-85)/4)*smooth((108-c[:,1])/4)*smooth((c[:,2]+12)/2)*smooth((-.25-c[:,2])/1.75)
 # Only wholly underwater seabed triangles. No dry corner or rock-material normal changes.
 chosen=(w>0)&(mat==3)&(v[f][:,:,2].max(1)<-.25)
 ids=np.flatnonzero(chosen);t=v[f[ids]].astype(float);face=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);length=np.linalg.norm(face,axis=1);assert np.all(length>1e-10);face/=length[:,None]
 n=original[ids].astype(float);dot=np.clip(np.einsum('fci,fi->fc',n,face),-1,1);angle=np.arccos(dot);cap=math.radians(10)
 tangent=n-face[:,None,:]*dot[:,:,None];tangent/=np.maximum(np.linalg.norm(tangent,axis=2,keepdims=True),1e-20)
 target=face[:,None,:]*math.cos(cap)+tangent*math.sin(cap);target=np.where((angle>cap)[:,:,None],target,n)
 mix=n+(target-n)*w[ids,None,None];mix/=np.maximum(np.linalg.norm(mix,axis=2,keepdims=True),1e-20)
 changed=(angle>cap)&(w[ids,None]>0);nr=raw.copy();part=nr[ids];part[changed]=mix[changed].astype(np.float32);nr[ids]=part
 mesh=m.copy();mesh.name='SM_Island02_ArchNormals01';o.data=mesh;mesh.attributes['custom_normal'].data.foreach_set('vector',nr.ravel());mesh.update();bpy.context.view_layer.update()
 actual=arr(mesh.corner_normals,'vector',3).reshape(-1,3,3);fixed=np.ones((len(f),3),bool);fixed[ids]=~changed;assert np.array_equal(actual[fixed],original[fixed])
 def check():
  mm=bpy.data.objects['SM_Island02_Continuous69'].data
  assert np.array_equal(arr(mm.vertices,'co',3),v) and np.array_equal(arr(mm.loops,'vertex_index',dtype=np.int32).reshape(-1,3),f) and np.array_equal(arr(mm.polygons,'material_index',dtype=np.int32),mat)
  assert np.array_equal(arr(mm.corner_normals,'vector',3).reshape(-1,3,3),actual)
  assert all(np.array_equal(arr(x.data,'uv',2),uv[x.name]) for x in mm.uv_layers) and all(np.array_equal(arr(x.data,'color',4),colors[x.name]) for x in mm.color_attributes)
  assert [x.name for x in mm.materials]==materials and protected()==before
 check();np.savez_compressed(H/'normal-change.npz',face_ids=ids,changed_corners=changed,weights=w[ids],before=original[ids],after=actual[ids])
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(TARGET),compress=True,check_existing=False);bpy.ops.wm.open_mainfile(filepath=str(TARGET),use_scripts=False,load_ui=False);check()
 r=dict(result='LOCAL_NORMAL_SOURCE_SAVED_REOPENED',pid=os.getpid(),source=str(TARGET),sha256=sha(TARGET),original_sha256=sha(P),selected_faces=len(ids),changed_faces=int(changed.any(1).sum()),changed_corners=int(changed.sum()),protected_objects=len(before),positions_topology_uv_colors_materials_exact=True,all_unselected_corner_normals_exact=True,dry_normals_exact=True,central_passage_geometry_exact=True,cap_degrees=10,clean=not bpy.data.is_dirty,whole_goal_accepted=False);write('source-manifest.json',r);return r
def export():
 manifest=json.loads((H/'source-manifest.json').read_text());assert sha(TARGET)==manifest['sha256'] and not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==TARGET.resolve()
 o=bpy.data.objects['SM_Island02_Continuous69'];m=o.data;v=arr(m.vertices,'co',3);f=arr(m.loops,'vertex_index',dtype=np.int32).reshape(-1,3);n=arr(m.corner_normals,'vector',3).reshape(-1,3,3);mat=arr(m.polygons,'material_index',dtype=np.int32);uv=arr(m.uv_layers.active.data,'uv',2).reshape(-1,3,2)
 np.savez_compressed(H/'native-expectations.npz',vertices_cm=v*np.array([100,-100,100],np.float32),triangles=f,normals=n*np.array([1,-1,1],np.float32),material_indices=mat,corner_uv=uv)
 name='SM_Island02_ArchNormals01';file=H/(name+'.fbx');assert not file.exists();o.name=name;bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
 try:bpy.ops.export_scene.fbx(filepath=str(file),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=True,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=True,path_mode='STRIP',embed_textures=False,colors_type='LINEAR',prioritize_active_color=True)
 finally:bpy.ops.wm.open_mainfile(filepath=str(TARGET),use_scripts=False,load_ui=False)
 assert not bpy.data.is_dirty and sha(P)==BASE
 r=dict(result='LOCAL_NORMAL_SOURCE_EXPORTED',source=str(TARGET),source_sha256=sha(TARGET),mesh=name,fbx=str(file),fbx_sha256=sha(file),vertices=len(v),triangles=len(f),material_slots=[x.name for x in bpy.data.objects['SM_Island02_Continuous69'].data.materials],expectations_sha256=sha(H/'native-expectations.npz'));write('export-manifest.json',r);return r
def close():
 assert not bpy.data.is_dirty;r=dict(result='NORMAL_SOURCE_OWNER_CLOSED',pid=os.getpid(),file=bpy.data.filepath);write('source-closed.json',r)
 from bl_ext.user_default.mcp import mcp_to_blender_server
 mcp_to_blender_server.stop();return r
