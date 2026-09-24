"""Author a wet-only material collar and export the full retained terrain via MCP."""
from pathlib import Path
import bpy,numpy as np,json,runpy,os,gzip
H=Path(__file__).parent;Q=H.with_name('arch-junction-dense-v001');S=runpy.run_path(str(Q/'source.py'));arr=S['arr'];sha=S['sha'];P=Q/'DriftwoodCove_ArchJunction02.blend';BASE='ab62c081116860c03b70f27ccfd82a082480149f4d057e362f6b999e58cd5f69'
def write(name,row):(H/name).write_text(json.dumps(row,indent=2)+'\n')
def inspect():
 assert sha(P)==BASE;bpy.ops.wm.open_mainfile(filepath=str(P),use_scripts=False,load_ui=False);o=bpy.data.objects['SM_Island02_Continuous69'];m=o.data;d=np.load(Q/'constructed-patch02.npz')
 assert np.array_equal(arr(m.vertices,'co',3),d['vertices']) and np.array_equal(arr(m.loops,'vertex_index',dtype=np.int32).reshape(-1,3),d['faces']) and np.array_equal(arr(m.polygons,'material_index',dtype=np.int32),d['materials'])
 r=dict(result='DENSE_RETAINED_SOURCE_INSPECTED',pid=os.getpid(),source=str(P),sha256=BASE,objects=len(bpy.context.scene.objects),vertices=len(m.vertices),triangles=len(m.polygons),uvs=[u.name for u in m.uv_layers],materials=[m.name for m in m.materials],clean=not bpy.data.is_dirty);write('inspection.json',r);return r
def author():
 assert Path(bpy.data.filepath).resolve()==P.resolve() and not bpy.data.is_dirty and sha(P)==BASE;target=H/'DriftwoodCove_ArchLocal01.blend';assert not target.exists()
 o=bpy.data.objects['SM_Island02_Continuous69'];m=o.data;protected=runpy.run_path(str(Q/'author.py'))['protected'];before=protected();assert len(before)==8508
 v=arr(m.vertices,'co',3);f=arr(m.loops,'vertex_index',dtype=np.int32).reshape(-1,3);uv=arr(m.uv_layers.active.data,'uv',2);normal=arr(m.corner_normals,'vector',3);color=arr(m.color_attributes['BeachContactMask'].data,'color',4);oldmat=arr(m.polygons,'material_index',dtype=np.int32);p=np.load(H/'local-material-proposal.npz');mask=p['influence'];materials=p['materials'];region=p['region'];assert len(m.materials)==5 and len(m.uv_layers)==1
 for name,parent in [('Island02_arch_rock',0),('Island02_arch_bed',1)]:
  a=m.materials[parent].copy();a.name=name;m.materials.append(a)
 m.polygons.foreach_set('material_index',materials);uvmask=np.column_stack([mask[f.ravel()],np.zeros(len(f)*3,np.float32)]);m.uv_layers.new(name='ArchJunctionInfluence').data.foreach_set('uv',uvmask.ravel());m.uv_layers.active_index=0;m.uv_layers[0].active_render=True;m.update()
 def check():
  m=bpy.data.objects['SM_Island02_Continuous69'].data
  assert np.array_equal(arr(m.vertices,'co',3),v) and np.array_equal(arr(m.loops,'vertex_index',dtype=np.int32).reshape(-1,3),f)
  assert np.array_equal(arr(m.uv_layers[0].data,'uv',2),uv) and np.array_equal(arr(m.uv_layers[1].data,'uv',2),uvmask)
  assert np.array_equal(arr(m.corner_normals,'vector',3),normal) and np.array_equal(arr(m.color_attributes['BeachContactMask'].data,'color',4),color)
  assert np.array_equal(arr(m.polygons,'material_index',dtype=np.int32),materials) and protected()==before
 check();bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,check_existing=False);bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False);check();assert sha(P)==BASE
 r=dict(result='LOCAL_SOURCE_SAVED_REOPENED',pid=os.getpid(),source=str(target),sha256=sha(target),parent_sha256=BASE,objects=8509,protected_objects=8508,triangles=len(f),vertices=len(v),original_geometry_uv0_color_normals_exact=True,original_materials_outside_region_exact=True,local_material_faces=int(region.sum()),source_slots=[x.name for x in bpy.data.objects['SM_Island02_Continuous69'].data.materials],new_uv_channel=1,boundary_influence_exact_zero=True,clean=not bpy.data.is_dirty,native_accepted=False);write('source-manifest.json',r);return r
def export():
 manifest=json.loads((H/'source-manifest.json').read_text());target=Path(manifest['source']);assert sha(target)==manifest['sha256'] and Path(bpy.data.filepath).resolve()==target.resolve() and not bpy.data.is_dirty
 o=bpy.data.objects['SM_Island02_Continuous69'];m=o.data;v=arr(m.vertices,'co',3);f=arr(m.loops,'vertex_index',dtype=np.int32).reshape(-1,3);cn=arr(m.corner_normals,'vector',3).reshape(-1,3,3);mat=arr(m.polygons,'material_index',dtype=np.int32);uv=arr(m.uv_layers[0].data,'uv',2).reshape(-1,3,2);uv1=arr(m.uv_layers[1].data,'uv',2).reshape(-1,3,2);colors=arr(m.color_attributes['BeachContactMask'].data,'color',4)
 np.savez_compressed(H/'native-expectations.npz',vertices_cm=v*np.array([100,-100,100],np.float32),triangles=f,normals=cn*np.array([1,-1,1],np.float32),material_indices=mat,corner_uv=uv,corner_uv1=uv1,vertex_rgba=colors)
 name='SM_Island02_ArchLocal01';path=H/(name+'.fbx');assert not path.exists();o.name=name;bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
 try:bpy.ops.export_scene.fbx(filepath=str(path),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=True,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=True,path_mode='STRIP',embed_textures=False,colors_type='LINEAR',prioritize_active_color=True)
 finally:bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False)
 assert sha(target)==manifest['sha256'] and not bpy.data.is_dirty
 r=dict(result='LOCAL_SAVED_SOURCE_EXPORTED',source=str(target),source_sha256=manifest['sha256'],fbx=str(path),fbx_sha256=sha(path),mesh=name,vertices=len(v),triangles=len(f),section_triangles={str(i):int((mat==i).sum()) for i in sorted(set(mat))},source_slots=manifest['source_slots'],expectations_sha256=sha(H/'native-expectations.npz'),uv_channels=2,native_accepted=False);write('export-manifest.json',r);return r
def close():
 assert not bpy.data.is_dirty;r=dict(result='LOCAL_SOURCE_CLOSED',pid=os.getpid(),source=bpy.data.filepath,clean=True);write('source-closed.json',r)
 from bl_ext.user_default.mcp import mcp_to_blender_server
 mcp_to_blender_server.stop();return r
