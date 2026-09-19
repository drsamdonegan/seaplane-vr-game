"""Author the isolated feathered beach contact section through Blender MCP."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,os,runpy,gzip
H=Path(__file__).parent;P=H.parent;SOURCE=P/'DriftwoodCove_BeachFoot01.blend';BASE='afcd689404097216c0f8854eacd78d921677bea9e1ba5a07436727f7bab532f8'
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def array(c,k,n=1,dtype=np.float32):
 a=np.empty(len(c)*n,dtype);c.foreach_get(k,a);return a.reshape(-1,n) if n>1 else a
def write(n,r):(H/n).write_text(json.dumps(r,indent=2)+'\n')
def others():return runpy.run_path(str(P.with_name('beach-polish-v001')/'source.py'))['other_objects']()
def inspect():
 assert sha(SOURCE)==BASE;bpy.ops.wm.open_mainfile(filepath=str(SOURCE),use_scripts=False,load_ui=False);o=bpy.data.objects['SM_Island02_Continuous69'];m=o.data;colors=[]
 for c in m.color_attributes:
  a=array(c.data,'color',4);colors.append(dict(name=c.name,domain=c.domain,data_type=c.data_type,count=len(c.data),channel_min=a.min(0).tolist(),channel_max=a.max(0).tolist(),sha256=hashlib.sha256(a.tobytes()).hexdigest()))
 r=dict(result='BEACH_FOOT2_SOURCE_INSPECTED',pid=os.getpid(),source=str(SOURCE),sha256=BASE,mesh=m.name,objects=len(bpy.context.scene.objects),colors=colors,active_color=m.color_attributes.active_color.name if m.color_attributes.active_color else None,render_color_index=m.color_attributes.render_color_index,uv_layers=[x.name for x in m.uv_layers],material_slots=[x.name for x in m.materials],clean=not bpy.data.is_dirty);write('source-inspection.json',r);return r

def author():
 assert Path(bpy.data.filepath).resolve()==SOURCE.resolve() and not bpy.data.is_dirty and sha(SOURCE)==BASE
 cfg=json.loads((H/'profile-config.json').read_text());target=H/cfg['target_blend'];assert not target.exists()
 proposal=json.loads((H/'contact-proposal.json').read_text());assert sha(H/'contact-mask.npz')==proposal['mask_sha256'];mask=np.load(H/'contact-mask.npz');ids=mask['face_ids'];weights=mask['vertex_weights']
 before=others();assert len(before)==7909;(H/'objects-before.json.gz').write_bytes(gzip.compress(json.dumps(before).encode(),mtime=0))
 o=bpy.data.objects['SM_Island02_Continuous69'];old=o.data;assert not old.color_attributes
 v=array(old.vertices,'co',3);f=array(old.loops,'vertex_index',dtype=np.int32);cn=array(old.corner_normals,'vector',3);mat=array(old.polygons,'material_index',dtype=np.int32);uvs={x.name:array(x.data,'uv',2) for x in old.uv_layers};expected=mat.copy();expected[ids]=4
 assert np.all(mat[mask['foot_faces']]==0) and np.all(mat[mask['sand_band_faces']]==1)
 # The prior mesh has no vertex colors: Unreal's implicit default is white RGBA.
 # Preserve G/B/A=1 everywhere; only the contact material reads our new red mask.
 rgba=np.ones((len(v),4),np.float32);contact_vertices=np.unique(f.reshape(-1,3)[ids]);rgba[contact_vertices,0]=weights[contact_vertices]
 mesh=old.copy();mesh.name=cfg['target_mesh'];o.data=mesh;preview=old.materials[0].copy();preview.name='Island02_beach_contact';mesh.materials.append(preview)
 mesh.polygons.foreach_set('material_index',expected);color=mesh.color_attributes.new(name='BeachContactMask',type='FLOAT_COLOR',domain='POINT');color.data.foreach_set('color',rgba.reshape(-1));mesh.color_attributes.active_color=color;mesh.color_attributes.render_color_index=0;mesh.update()
 def check():
  m=bpy.data.objects['SM_Island02_Continuous69'].data
  assert np.array_equal(array(m.vertices,'co',3),v) and np.array_equal(array(m.loops,'vertex_index',dtype=np.int32),f) and np.array_equal(array(m.corner_normals,'vector',3),cn)
  assert np.array_equal(array(m.polygons,'material_index',dtype=np.int32),expected) and np.array_equal(array(m.color_attributes['BeachContactMask'].data,'color',4),rgba)
  assert all(np.array_equal(array(x.data,'uv',2),uvs[x.name]) for x in m.uv_layers) and others()==before
 check();bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,check_existing=False);bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False);check()
 np.savez_compressed(H/'expected-colors.npz',vertex_rgba=rgba)
 r=dict(result='BEACH_FOOT2_SOURCE_SAVED_REOPENED',pid=os.getpid(),source=str(target),sha256=sha(target),parent_sha256=BASE,objects=len(bpy.context.scene.objects),contact_faces=len(ids),contact_vertices=len(contact_vertices),all_positions_topology_normals_uv_exact=True,other_objects_exact=len(before),color_attribute='BeachContactMask',color_domain='POINT',previous_color_default='No source colors; preserve implicit white GBA',green_blue_alpha_exactly_one=True,expected_colors_sha256=sha(H/'expected-colors.npz'),clean=not bpy.data.is_dirty,whole_goal_accepted=False);write('source-manifest.json',r);return r

def export():
 cfg=json.loads((H/'profile-config.json').read_text());target=H/cfg['target_blend'];manifest=json.loads((H/'source-manifest.json').read_text());assert sha(target)==manifest['sha256'] and Path(bpy.data.filepath).resolve()==target.resolve() and not bpy.data.is_dirty
 o=bpy.data.objects['SM_Island02_Continuous69'];m=o.data;v=array(m.vertices,'co',3);f=array(m.loops,'vertex_index',dtype=np.int32).reshape(-1,3);cn=array(m.corner_normals,'vector',3).reshape(-1,3,3);mat=array(m.polygons,'material_index',dtype=np.int32);uv=array(m.uv_layers.active.data,'uv',2).reshape(-1,3,2)
 np.savez_compressed(H/'native-expectations.npz',vertices_cm=v*np.array([100,-100,100],np.float32),triangles=f,normals=cn*np.array([1,-1,1],np.float32),material_indices=mat,corner_uv=uv)
 name=cfg['target_mesh'];path=H/(name+'.fbx');assert not path.exists();o.name=name;bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
 try:bpy.ops.export_scene.fbx(filepath=str(path),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=True,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=True,path_mode='STRIP',embed_textures=False,colors_type='LINEAR',prioritize_active_color=True)
 finally:bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False)
 assert sha(target)==manifest['sha256'] and not bpy.data.is_dirty
 r=dict(result='BEACH_FOOT2_SAVED_SOURCE_EXPORTED',source=str(target),source_sha256=manifest['sha256'],fbx=str(path),fbx_sha256=sha(path),fbx_bytes=path.stat().st_size,mesh=name,vertices=len(v),triangles=len(f),section_triangles={str(i):int((mat==i).sum()) for i in sorted(set(mat))},material_slots=[x.name for x in bpy.data.objects['SM_Island02_Continuous69'].data.materials],expectations_sha256=sha(H/'native-expectations.npz'),colors_sha256=sha(H/'expected-colors.npz'),fbx_colors='LINEAR',native_accepted=False);write('export-manifest.json',r);return r

def close():
 assert not bpy.data.is_dirty;write('source-closed.json',dict(pid=os.getpid(),path=bpy.data.filepath,clean=True))
 from bl_ext.user_default.mcp import mcp_to_blender_server
 mcp_to_blender_server.stop();return dict(result='BEACH_FOOT2_BLENDER_CLOSED',pid=os.getpid())
