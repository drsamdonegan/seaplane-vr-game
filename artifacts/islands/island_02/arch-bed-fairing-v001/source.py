"""Versioned coarse coupled wall/bed shape study, executed through Blender MCP."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,os
H=Path(__file__).parent
P=H.with_name('arch-corner-study-v001')/'ArchCornerStudy02.blend'
BASE='f47a51e3b24424170f8dfa17005da24294763068806f8bd40e4df4df414b6fcb'
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def arr(c,k,n=1,dtype=np.float32):
 a=np.empty(len(c)*n,dtype);c.foreach_get(k,a);return a.reshape(-1,n) if n>1 else a
def write(n,r):(H/n).write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8')
def inspect():
 assert sha(P)==BASE;bpy.ops.wm.open_mainfile(filepath=str(P),use_scripts=False,load_ui=False)
 r=dict(result='COARSE_CONTROL_INSPECTED',pid=os.getpid(),source=str(P),sha256=sha(P),objects=[dict(name=o.name,vertices=len(o.data.vertices),triangles=len(o.data.polygons)) for o in bpy.context.scene.objects if o.type=='MESH'],clean=not bpy.data.is_dirty)
 write('source-inspection.json',r);return r
def author():
 assert Path(bpy.data.filepath).resolve()==P.resolve() and not bpy.data.is_dirty
 d=np.load(H/'proposal.npz');control=bpy.data.objects['SM_ArchCorner_Control02'];m=control.data
 assert np.array_equal(arr(m.vertices,'co',3)*[1,-1,1],d['before'])
 assert np.array_equal(arr(m.loops,'vertex_index',dtype=np.int32).reshape(-1,3),d['faces'])
 for other in list(bpy.data.objects):
  if other!=control:bpy.data.objects.remove(other,do_unlink=True)
 control.name='SM_ArchFairing_Control01';candidate=control.copy();candidate.data=control.data.copy();candidate.name='SM_ArchFairing_Coupled01';bpy.context.scene.collection.objects.link(candidate)
 candidate.data.vertices.foreach_set('co',(d['after']*[1,-1,1]).astype(np.float32).ravel());candidate.data.update()
 for o in (control,candidate):
  if 'custom_normal' in o.data.attributes:o.data.attributes.remove(o.data.attributes['custom_normal'])
  o.data.polygons.foreach_set('use_smooth',np.ones(len(o.data.polygons),bool));o.data.update()
 target=H/'ArchBedFairing01.blend';assert not target.exists();bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,check_existing=False);bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False)
 assert sha(P)==BASE
 for name,key in [('SM_ArchFairing_Control01','before'),('SM_ArchFairing_Coupled01','after')]:assert np.array_equal(arr(bpy.data.objects[name].data.vertices,'co',3)*[1,-1,1],d[key])
 r=dict(result='COUPLED_STUDY_SAVED_REOPENED',source=str(target),sha256=sha(target),original_sha256=BASE,clean=not bpy.data.is_dirty);write('source-manifest.json',r);return r
def export():
 manifest=json.loads((H/'source-manifest.json').read_text());assert sha(manifest['source'])==manifest['sha256'] and not bpy.data.is_dirty;rows=[]
 for name in ('SM_ArchFairing_Control01','SM_ArchFairing_Coupled01'):
  o=bpy.data.objects[name];bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;file=H/(name+'.fbx');assert not file.exists();m=o.data
  np.savez_compressed(H/(name+'-expectations.npz'),vertices_cm=arr(m.vertices,'co',3)*np.array([100,-100,100],np.float32),triangles=arr(m.loops,'vertex_index',dtype=np.int32).reshape(-1,3),material_indices=arr(m.polygons,'material_index',dtype=np.int32))
  bpy.ops.export_scene.fbx(filepath=str(file),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=True,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=True,path_mode='STRIP',embed_textures=False,colors_type='LINEAR',prioritize_active_color=True)
  rows.append(dict(mesh=name,fbx=str(file),sha256=sha(file),vertices=len(m.vertices),triangles=len(m.polygons),materials=[x.name for x in m.materials]))
 bpy.ops.wm.open_mainfile(filepath=manifest['source'],use_scripts=False,load_ui=False)
 r=dict(result='COUPLED_STUDY_PAIR_EXPORTED',source=manifest['source'],source_sha256=manifest['sha256'],meshes=rows,clean=not bpy.data.is_dirty);write('export-manifest.json',r);return r
def close():
 assert not bpy.data.is_dirty;write('source-closed.json',dict(pid=os.getpid(),source=bpy.data.filepath,clean=True))
 from bl_ext.user_default.mcp import mcp_to_blender_server
 mcp_to_blender_server.stop();return dict(result='CLOSED')
