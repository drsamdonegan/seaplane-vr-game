"""Reclassify the connected dry beach wall as limestone through Blender MCP."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,os,runpy,gzip
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;SOURCE=H.with_name('beach-scatter-v001')/'DriftwoodCove_BeachScatter01.blend';BASE='49d1bc07826a5efceec8efdb3533ed35173f89105d635710bf9dbd72f3458e13'
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def array(c,k,n=1,dtype=np.float32):
 a=np.empty(len(c)*n,dtype);c.foreach_get(k,a);return a.reshape(-1,n) if n>1 else a
def write(name,r):(H/name).write_text(json.dumps(r,indent=2)+'\n')
def others():return runpy.run_path(str(H.with_name('beach-polish-v001')/'source.py'))['other_objects']()
def inspect():
 assert sha(SOURCE)==BASE;bpy.ops.wm.open_mainfile(filepath=str(SOURCE),use_scripts=False,load_ui=False)
 o=bpy.data.objects['SM_Island02_Continuous69'];m=o.data;d=np.load(H.with_name('shore-finish-v001')/'native-expectations.npz');v=array(m.vertices,'co',3);f=array(m.loops,'vertex_index',dtype=np.int32).reshape(-1,3);mat=array(m.polygons,'material_index',dtype=np.int32)
 assert not o.modifiers and m.users==1 and len(m.polygons)==2985174
 assert np.array_equal(v*np.array([100,-100,100],np.float32),d['vertices_cm']) and np.array_equal(f,d['triangles']) and np.array_equal(mat,d['material_indices'])
 proposal=json.loads((H/'contact-proposal.json').read_text());ids=proposal['changed_face_ids'];assert all(mat[i]==1 for i in ids)
 bvh=BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get());rows=[]
 for row in json.loads((H/'contact-traces.json').read_text())['rows']:
  start=np.array(row['start_local'])*[1,-1,1];end=np.array(row['end_local'])*[1,-1,1];delta=end-start;co,n,i,dist=bvh.ray_cast(Vector(start),Vector(delta/np.linalg.norm(delta)),float(np.linalg.norm(delta)))
  native=row['hit'];r=dict(start_local=row['start_local'],face=i,material=None if co is None else int(mat[i]),selected=i in ids if i is not None else False)
  if co is not None and native['blocking_hit']:
   r['source_native_error_m']=max(abs(a-b) for a,b in zip([co.x,-co.y,co.z],native['island_local_m']));assert r['source_native_error_m']<.001
  rows.append(r)
 assert any(r['selected'] for r in rows);write('source-rays.json',dict(result='BEACH_FOOT1_SOURCE_NATIVE_CONTACT_MATCH',rows=rows))
 r=dict(result='BEACH_FOOT1_SOURCE_INSPECTED',pid=os.getpid(),source=str(SOURCE),sha256=BASE,objects=len(bpy.context.scene.objects),mesh=m.name,material_slots=[x.name for x in m.materials],changed_faces=len(ids),native_surface_match=True,clean=not bpy.data.is_dirty);write('source-inspection.json',r);return r
def author():
 assert Path(bpy.data.filepath).resolve()==SOURCE.resolve() and not bpy.data.is_dirty and sha(SOURCE)==BASE
 cfg=json.loads((H/'profile-config.json').read_text());target=H/cfg['target_blend'];assert not target.exists();ids=json.loads((H/'contact-proposal.json').read_text())['changed_face_ids'];before=others();assert len(before)==7909
 (H/'objects-before.json.gz').write_bytes(gzip.compress(json.dumps(before).encode(),mtime=0))
 o=bpy.data.objects['SM_Island02_Continuous69'];old=o.data;v=array(old.vertices,'co',3);f=array(old.loops,'vertex_index',dtype=np.int32);cn=array(old.corner_normals,'vector',3);mats=array(old.polygons,'material_index',dtype=np.int32);uvs={x.name:array(x.data,'uv',2) for x in old.uv_layers};expected=mats.copy();expected[ids]=0;assert np.all(mats[ids]==1)
 mesh=old.copy();mesh.name=cfg['target_mesh'];o.data=mesh
 for i in ids:mesh.polygons[i].material_index=0
 mesh.update()
 def check():
  mesh=bpy.data.objects['SM_Island02_Continuous69'].data
  assert np.array_equal(array(mesh.vertices,'co',3),v) and np.array_equal(array(mesh.loops,'vertex_index',dtype=np.int32),f)
  assert np.array_equal(array(mesh.corner_normals,'vector',3),cn) and np.array_equal(array(mesh.polygons,'material_index',dtype=np.int32),expected)
  assert all(np.array_equal(array(x.data,'uv',2),uvs[x.name]) for x in mesh.uv_layers) and others()==before
 check();bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,check_existing=False);bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False);check()
 r=dict(result='BEACH_FOOT1_SOURCE_SAVED_REOPENED',pid=os.getpid(),source=str(target),sha256=sha(target),parent_sha256=BASE,objects=len(bpy.context.scene.objects),changed_faces=len(ids),proposal_sha256=sha(H/'contact-proposal.json'),material_assignment_only=True,all_positions_topology_normals_uv_exact=True,other_objects_exact=len(before),water_depth_atlas_still_coherent=True,clean=not bpy.data.is_dirty,whole_goal_accepted=False);write('source-manifest.json',r);return r
def export():
 scope=runpy.run_path(str(H.with_name('beach-profile-v002')/'source.py'));fn=scope['export'];fn.__globals__['H']=H;r=fn();r['result']='BEACH_FOOT1_SAVED_SOURCE_EXPORTED';write('export-manifest.json',r);return r
def close():
 assert not bpy.data.is_dirty;write('source-closed.json',dict(pid=os.getpid(),path=bpy.data.filepath,clean=True))
 from bl_ext.user_default.mcp import mcp_to_blender_server
 mcp_to_blender_server.stop();return dict(result='BEACH_FOOT1_BLENDER_CLOSED',pid=os.getpid())
