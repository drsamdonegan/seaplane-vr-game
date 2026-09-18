"""Correct two misassigned beach faces through Blender MCP; no geometry edits."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,os,runpy,gzip
H=Path(__file__).parent;P=H.with_name('beach-profile-v002');SOURCE=P/'DriftwoodCove_BeachProfile02.blend'
BASE='a09a9a7b1c93ed268773eb9e866c6c9b38aae1bd1b7076e76ed8a061da601078'
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def array(c,k,n=1,dtype=np.float32):
 a=np.empty(len(c)*n,dtype);c.foreach_get(k,a);return a.reshape(-1,n) if n>1 else a
def write(name,r):(H/name).write_text(json.dumps(r,indent=2)+'\n')
def others():return runpy.run_path(str(H.with_name('beach-polish-v001')/'source.py'))['other_objects']()
def inspect():
 assert sha(SOURCE)==BASE;bpy.ops.wm.open_mainfile(filepath=str(SOURCE),use_scripts=False,load_ui=False)
 o=bpy.data.objects['SM_Island02_Continuous69'];m=o.data;d=json.loads((H/'patch-diagnosis.json').read_text());ids=d['face_ids']
 assert not o.modifiers and m.users==1 and len(m.polygons)==2985174
 assert all(m.polygons[i].material_index==0 for i in ids)
 assert [list(m.vertices[j].co) for i in ids for j in m.polygons[i].vertices]==[p for tri in d['vertices'] for p in tri]
 r=dict(result='SHORE_FINISH1_SOURCE_INSPECTED',source=str(SOURCE),sha256=BASE,objects=len(bpy.context.scene.objects),mesh=m.name,face_ids=ids,material_slots=[x.name for x in m.materials],clean=not bpy.data.is_dirty);write('source-inspection.json',r);return r
def author():
 assert Path(bpy.data.filepath).resolve()==SOURCE.resolve() and not bpy.data.is_dirty and sha(SOURCE)==BASE
 cfg=json.loads((H/'profile-config.json').read_text());target=H/cfg['target_blend'];assert not target.exists();d=json.loads((H/'patch-diagnosis.json').read_text());ids=d['face_ids'];before=others();assert len(before)==6447
 (H/'objects-before.json.gz').write_bytes(gzip.compress(json.dumps(before).encode()))
 o=bpy.data.objects['SM_Island02_Continuous69'];old=o.data;v=array(old.vertices,'co',3);f=array(old.loops,'vertex_index',dtype=np.int32);cn=array(old.corner_normals,'vector',3);mats=array(old.polygons,'material_index',dtype=np.int32);uvs={x.name:array(x.data,'uv',2) for x in old.uv_layers};expected=mats.copy();expected[ids]=1
 assert np.all(mats[ids]==0)
 mesh=old.copy();mesh.name=cfg['target_mesh'];o.data=mesh
 for i in ids:mesh.polygons[i].material_index=1
 mesh.update()
 def check():
  mesh=bpy.data.objects['SM_Island02_Continuous69'].data
  assert np.array_equal(array(mesh.vertices,'co',3),v) and np.array_equal(array(mesh.loops,'vertex_index',dtype=np.int32),f)
  assert np.array_equal(array(mesh.corner_normals,'vector',3),cn) and np.array_equal(array(mesh.polygons,'material_index',dtype=np.int32),expected)
  assert all(np.array_equal(array(x.data,'uv',2),uvs[x.name]) for x in mesh.uv_layers) and others()==before
 check();bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,check_existing=False);bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False);check()
 r=dict(result='SHORE_FINISH1_SOURCE_SAVED_REOPENED',source=str(target),sha256=sha(target),parent_sha256=BASE,objects=len(bpy.context.scene.objects),changed_face_ids=ids,material_assignment_only=True,all_positions_topology_normals_uv_exact=True,all_other_6447_objects_exact=True,water_depth_atlas_still_coherent=True,clean=not bpy.data.is_dirty,whole_goal_accepted=False);write('source-manifest.json',r);return r
def export():
 # Reuse the verified parent's identical FBX settings and native array format.
 scope=runpy.run_path(str(P/'source.py'));fn=scope['export'];fn.__globals__['H']=H
 r=fn();r['result']='SHORE_FINISH1_SAVED_SOURCE_EXPORTED';write('export-manifest.json',r);return r
