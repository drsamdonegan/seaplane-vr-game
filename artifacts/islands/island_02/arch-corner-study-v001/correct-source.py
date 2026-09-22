from pathlib import Path
import bpy,numpy as np,json,os,runpy
H=Path(__file__).parent;S=runpy.run_path(str(H/'source.py'));arr=S['arr'];sha=S['sha'];write=S['write']
def run():
 m1=json.loads((H/'prototype-manifest.json').read_text());path=Path(m1['source']);assert sha(path)==m1['sha256'];assert not bpy.data.is_dirty;bpy.ops.wm.open_mainfile(filepath=str(path),use_scripts=False,load_ui=False);assert len(bpy.context.scene.objects)==2
 d=np.load(H/'prototype02-arrays.npz');before=d['before'];after=d['after'];faces=d['faces'];keep=d['keep_faces'];old=bpy.data.objects['SM_ArchCorner_Control01'].data;assert np.array_equal(arr(old.vertices,'co',3)*[1,-1,1],before);uv=arr(old.uv_layers.active.data,'uv',2).reshape(-1,3,2)[keep];mat=arr(old.polygons,'material_index',dtype=np.int32)[keep];colors={layer.name:arr(layer.data,'color',4) for layer in old.color_attributes};materials=list(old.materials)
 scene=bpy.data.scenes.new('ArchCornerStudy02');objects=[]
 for label,v in [('Control',before),('Eroded',after)]:
  name='SM_ArchCorner_'+label+'02';mesh=bpy.data.meshes.new(name);mesh.from_pydata((v*[1,-1,1]).tolist(),[],faces.tolist());mesh.update()
  for material in materials:mesh.materials.append(material)
  mesh.polygons.foreach_set('material_index',mat);mesh.polygons.foreach_set('use_smooth',np.ones(len(faces),bool));mesh.uv_layers.new(name='UVMap').data.foreach_set('uv',uv.ravel())
  for name_,c in colors.items():mesh.color_attributes.new(name=name_,type='FLOAT_COLOR',domain='POINT').data.foreach_set('color',c.ravel())
  obj=bpy.data.objects.new(name,mesh);scene.collection.objects.link(obj);objects.append(obj)
 bpy.context.window.scene=scene
 for other in list(bpy.data.scenes):
  if other!=scene:bpy.data.scenes.remove(other)
 for other in list(bpy.data.objects):
  if other not in objects:bpy.data.objects.remove(other,do_unlink=True)
 bpy.data.orphans_purge(do_recursive=True);bpy.context.preferences.filepaths.save_version=0;target=H/'ArchCornerStudy02.blend';assert not target.exists();bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,check_existing=False);bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty
 rows=[]
 for label,expected in [('Control',before),('Eroded',after)]:
  name='SM_ArchCorner_'+label+'02';o=bpy.data.objects[name];mesh=o.data;v=arr(mesh.vertices,'co',3);f=arr(mesh.loops,'vertex_index',dtype=np.int32).reshape(-1,3);assert np.array_equal(v*[1,-1,1],expected.astype(np.float32));assert np.array_equal(f,faces)
  np.savez_compressed(H/(name+'-expectations.npz'),vertices_cm=v*np.array([100,-100,100],np.float32),triangles=f,material_indices=mat)
  bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;file=H/(name+'.fbx');assert not file.exists()
  bpy.ops.export_scene.fbx(filepath=str(file),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=True,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=True,path_mode='STRIP',embed_textures=False,colors_type='LINEAR',prioritize_active_color=True)
  rows.append(dict(mesh=name,fbx=str(file),sha256=sha(file),vertices=len(v),triangles=len(f),materials=[m.name for m in mesh.materials]))
 bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False);assert sha(path)==m1['sha256'];assert sha(S['P'])==S['BASE'];r=dict(result='COARSE_CORNER02_SAVED_REOPENED_EXPORTED',pid=os.getpid(),source=str(target),source_sha256=sha(target),meshes=rows,source_clean=not bpy.data.is_dirty,scope='Corrected22,213-triangle diagnostic pair; previous failed concept and full production master retained. No production/visual acceptance.');write('export02-manifest.json',r);return r
