def export():
 manifest=json.loads((H/'source-manifest.json').read_text());target=Path(manifest['source']);assert sha(target)==manifest['sha256'] and Path(bpy.data.filepath).resolve()==target.resolve() and not bpy.data.is_dirty
 o=bpy.data.objects['SM_Island02_Continuous69'];m=o.data;v=arr(m.vertices,'co',3);f=arr(m.loops,'vertex_index',dtype=np.int32).reshape(-1,3);cn=arr(m.corner_normals,'vector',3).reshape(-1,3,3);mat=arr(m.polygons,'material_index',dtype=np.int32);uv=arr(m.uv_layers[0].data,'uv',2).reshape(-1,3,2);uv1=arr(m.uv_layers[1].data,'uv',2).reshape(-1,3,2);colors=arr(m.color_attributes['BeachContactMask'].data,'color',4)
 np.savez_compressed(H/'native-expectations.npz',vertices_cm=v*np.array([100,-100,100],np.float32),triangles=f,normals=cn*np.array([1,-1,1],np.float32),material_indices=mat,corner_uv=uv,corner_uv1=uv1,vertex_rgba=colors)
 name='SM_Island02_ArchContinuity01';path=H/(name+'.fbx');assert not path.exists();o.name=name;bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
 try:bpy.ops.export_scene.fbx(filepath=str(path),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=True,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=True,path_mode='STRIP',embed_textures=False,colors_type='LINEAR',prioritize_active_color=True)
 finally:bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False)
 assert sha(target)==manifest['sha256'] and not bpy.data.is_dirty
 r=dict(result='LOCAL_SAVED_SOURCE_EXPORTED',source=str(target),source_sha256=manifest['sha256'],fbx=str(path),fbx_sha256=sha(path),mesh=name,vertices=len(v),triangles=len(f),section_triangles={str(i):int((mat==i).sum()) for i in sorted(set(mat))},source_slots=manifest['source_slots'],expectations_sha256=sha(H/'native-expectations.npz'),uv_channels=2,native_accepted=False);write('export-manifest.json',r);return r
def close():
 assert not bpy.data.is_dirty;r=dict(result='LOCAL_SOURCE_CLOSED',pid=os.getpid(),source=bpy.data.filepath,clean=True);write('source-closed.json',r)
 from bl_ext.user_default.mcp import mcp_to_blender_server
 mcp_to_blender_server.stop();return r
