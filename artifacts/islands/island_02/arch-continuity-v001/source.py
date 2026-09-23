from pathlib import Path
import bpy,numpy as np,json,runpy,os
H=Path(__file__).parent;Q=H.with_name('arch-junction-local-v001');S=runpy.run_path(str(Q/'source.py'));arr=S['arr'];sha=S['sha'];P=Q/'DriftwoodCove_ArchLocal01.blend';BASE='ef6e6d8bfaef91d8b5c7221a45c49540bdb27b1f074d324b9feca34170c64d9b'
def write(name,row):(H/name).write_text(json.dumps(row,indent=2)+'\n')
def inspect():
 assert sha(P)==BASE;bpy.ops.wm.open_mainfile(filepath=str(P),use_scripts=False,load_ui=False);m=bpy.data.objects['SM_Island02_Continuous69'].data
 r=dict(result='LOCAL_SOURCE_INSPECTED',pid=os.getpid(),source=str(P),sha256=BASE,objects=len(bpy.context.scene.objects),vertices=len(m.vertices),triangles=len(m.polygons),uvs=[x.name for x in m.uv_layers],materials=[x.name for x in m.materials],clean=not bpy.data.is_dirty);assert r['triangles']==3049728 and len(m.uv_layers)==2 and r['clean'];write('inspection.json',r);return r
def author():
 assert Path(bpy.data.filepath).resolve()==P.resolve() and not bpy.data.is_dirty;target=H/'DriftwoodCove_ArchContinuity01.blend';assert not target.exists();m=bpy.data.objects['SM_Island02_Continuous69'].data
 protected=runpy.run_path(str(H.with_name('arch-junction-dense-v001')/'author.py'))['protected'];other=protected();v=arr(m.vertices,'co',3);f=arr(m.loops,'vertex_index',dtype=np.int32).reshape(-1,3);uv0=arr(m.uv_layers[0].data,'uv',2);uv1=arr(m.uv_layers[1].data,'uv',2).reshape(-1,3,2);normal=arr(m.corner_normals,'vector',3);colors=arr(m.color_attributes['BeachContactMask'].data,'color',4);mat=arr(m.polygons,'material_index',dtype=np.int32);proposal=np.load(H/'selector-proposal.npz');ids=proposal['face_ids'];assert np.array_equal(ids,np.flatnonzero(mat>=5));original_uv1=uv1.copy();uv1[ids,:,1]=proposal['corner_selector'];m.uv_layers[1].data.foreach_set('uv',uv1.ravel());m.update()
 def check():
  m=bpy.data.objects['SM_Island02_Continuous69'].data
  assert np.array_equal(arr(m.vertices,'co',3),v) and np.array_equal(arr(m.loops,'vertex_index',dtype=np.int32).reshape(-1,3),f)
  assert np.array_equal(arr(m.uv_layers[0].data,'uv',2),uv0) and np.array_equal(arr(m.uv_layers[1].data,'uv',2).reshape(-1,3,2),uv1)
  assert np.array_equal(uv1[:,:,0],original_uv1[:,:,0]) and np.array_equal(uv1[mat<5],original_uv1[mat<5])
  assert np.array_equal(arr(m.corner_normals,'vector',3),normal) and np.array_equal(arr(m.color_attributes['BeachContactMask'].data,'color',4),colors) and np.array_equal(arr(m.polygons,'material_index',dtype=np.int32),mat) and protected()==other
 check();bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,check_existing=False);bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False);check();assert sha(P)==BASE
 r=dict(result='CONTINUOUS_SOURCE_SAVED_REOPENED',pid=os.getpid(),source=str(target),sha256=sha(target),parent_sha256=BASE,objects=8509,protected_objects=8508,triangles=len(f),vertices=len(v),geometry_uv0_uv1x_colors_normals_materials_exact=True,selector_faces=len(ids),source_slots=[x.name for x in bpy.data.objects['SM_Island02_Continuous69'].data.materials],clean=not bpy.data.is_dirty,native_accepted=False);write('source-manifest.json',r);return r
exec(compile((H/'export-functions.py').read_text(),str(H/'export-functions.py'),'exec'))
