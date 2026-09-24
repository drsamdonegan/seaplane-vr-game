from pathlib import Path
import bpy,numpy as np,json,runpy
H=Path(__file__).parent
S=runpy.run_path(str(H/'source.py'));array=S['array'];sha=S['sha'];write=S['write']
def export():
 cfg=json.loads((H/'profile-config.json').read_text());target=H/cfg['target_blend'];manifest=json.loads((H/'source-manifest.json').read_text());assert sha(target)==manifest['sha256'] and Path(bpy.data.filepath).resolve()==target.resolve() and not bpy.data.is_dirty
 o=bpy.data.objects['SM_Island02_Continuous69'];m=o.data;v=array(m.vertices,'co',3);f=array(m.loops,'vertex_index',dtype=np.int32).reshape(-1,3);cn=array(m.corner_normals,'vector',3).reshape(-1,3,3);mat=array(m.polygons,'material_index',dtype=np.int32);uv=array(m.uv_layers.active.data,'uv',2).reshape(-1,3,2)
 np.savez_compressed(H/'native-expectations.npz',vertices_cm=v*np.array([100,-100,100],np.float32),triangles=f,normals=cn*np.array([1,-1,1],np.float32),material_indices=mat,corner_uv=uv)
 name=cfg['target_mesh'];path=H/(name+'.fbx');assert not path.exists();o.name=name;bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
 try:bpy.ops.export_scene.fbx(filepath=str(path),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=True,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=True,path_mode='STRIP',embed_textures=False,colors_type='LINEAR',prioritize_active_color=True)
 finally:bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False)
 assert sha(target)==manifest['sha256'] and not bpy.data.is_dirty
 r=dict(result='SHORELINE_FORM1_SAVED_SOURCE_EXPORTED',source=str(target),source_sha256=manifest['sha256'],fbx=str(path),fbx_sha256=sha(path),fbx_bytes=path.stat().st_size,mesh=name,vertices=len(v),triangles=len(f),section_triangles={str(i):int((mat==i).sum()) for i in sorted(set(mat))},material_slots=[x.name for x in bpy.data.objects['SM_Island02_Continuous69'].data.materials],expectations_sha256=sha(H/'native-expectations.npz'),colors_sha256=sha(H/'expected-colors.npz'),fbx_colors='LINEAR',native_accepted=False);write('export-manifest.json',r);return r
