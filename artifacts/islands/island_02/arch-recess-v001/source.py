"""Versioned underwater-corner authoring through official Blender MCP."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,os,runpy,gzip
from mathutils import Vector
H=Path(__file__).parent;S=H.with_name('shoreline-form-v001');Q=H.with_name('coast-substrate-v001')
P=S/'DriftwoodCove_ShorelineForm01.blend';BASE='58f199118b2657fda7029aaf4df910c53a4c612dd41c836ed5db1bf7ab7b74b5';TARGET=H/'DriftwoodCove_ArchRecess01.blend'
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def array(c,k,n=1,dtype=np.float32):
 a=np.empty(len(c)*n,dtype);c.foreach_get(k,a);return a.reshape(-1,n) if n>1 else a
def write(n,r):(H/n).write_text(json.dumps(r,indent=2)+'\n')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def protected():
 sig=runpy.run_path(str(H.with_name('beach-scatter-v001')/'source.py'))['mesh_sig'];cache={};rows={}
 for o in bpy.context.scene.objects:
  if o.name=='SM_Island02_Continuous69':continue
  key=o.data.as_pointer() if o.data else 0
  if o.type=='MESH' and key not in cache:cache[key]=sig(o.data)
  rows[o.name]=dict(type=o.type,mesh=cache.get(key),matrix=[list(r) for r in o.matrix_world],materials=[m.name if m else None for m in o.data.materials] if o.type=='MESH' else [],parent=o.parent.name if o.parent else None)
 return rows
def inspect():
 assert sha(P)==BASE;bpy.ops.wm.open_mainfile(filepath=str(P),use_scripts=False,load_ui=False)
 o=bpy.data.objects['SM_Island02_Continuous69'];m=o.data;assert list(o.location)==[0,0,0] and list(o.scale)==[1,1,1] and not o.modifiers
 v=array(m.vertices,'co',3);f=array(m.loops,'vertex_index',dtype=np.int32).reshape(-1,3);mat=array(m.polygons,'material_index',dtype=np.int32)
 d=np.load(S/'native-expectations.npz');assert np.array_equal(v*np.array([100,-100,100],np.float32),d['vertices_cm']) and np.array_equal(f,d['triangles']) and np.array_equal(mat,d['material_indices'])
 q=np.load(Q/'corner-proposal.npz');proof=read(Q/'corner-proposal.json');assert sha(Q/'corner-proposal.npz')==proof['proposal_sha256'];assert proof['result']=='CORNER_PROPOSAL_ONLY'
 new=q['vertices'];ids=q['affected_faces'];assert np.array_equal(v,np.load(S/'proposal.npz')['vertices']);fixed=v[f,2].max(1)>=-.8;assert not np.any(fixed[ids]);assert np.array_equal(v[:,2],new[:,2]);assert not np.any(np.min(np.abs(v[f[ids],0]),axis=1)<11)
 a=v[f[ids]].astype(float);b=new[f[ids]].astype(float);na=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);nb=np.cross(b[:,1]-b[:,0],b[:,2]-b[:,0]);assert np.all(np.sum(na*nb,axis=1)>0)
 bounds=np.array(proof['changed_bounds_local_m']);near=[]
 for p in bpy.context.scene.objects:
  if p==o or p.type!='MESH':continue
  corners=np.array([list(p.matrix_world@Vector(c)) for c in p.bound_box])*[1,-1,1];lo=corners.min(0);hi=corners.max(0)
  if np.all(hi>=bounds[0]-.2) and np.all(lo<=bounds[1]+.2):near.append(dict(name=p.name,bounds=[lo.tolist(),hi.tolist()]))
 write('nearby-props.json',near)
 r=dict(result='ARCH_RECESS_SOURCE_INSPECTED',pid=os.getpid(),source=str(P),sha256=BASE,objects=len(bpy.context.scene.objects),vertices=len(v),triangles=len(f),proposal=proof,native_export_exact=True,all_faces_reaching_above_minus_0_8_exact=True,affected_faces_outside_abs_x_11=True,nearby_prop_bounds=near,clean=not bpy.data.is_dirty,whole_goal_accepted=False);write('source-inspection.json',r);return r
def author():
 assert Path(bpy.data.filepath).resolve()==P.resolve() and not bpy.data.is_dirty and sha(P)==BASE and not TARGET.exists()
 inspection=read(H/'source-inspection.json');assert inspection['result']=='ARCH_RECESS_SOURCE_INSPECTED';assert not inspection['nearby_prop_bounds'],'Nearby props require contact proof before authoring'
 q=np.load(Q/'corner-proposal.npz');new=q['vertices'];ids=q['affected_faces'];o=bpy.data.objects['SM_Island02_Continuous69'];old=o.data;v=array(old.vertices,'co',3);f=array(old.loops,'vertex_index',dtype=np.int32).reshape(-1,3);mat=array(old.polygons,'material_index',dtype=np.int32)
 original=array(old.corner_normals,'vector',3);raw=array(old.attributes['custom_normal'].data,'vector',3);uvs={x.name:array(x.data,'uv',2) for x in old.uv_layers};colors={x.name:array(x.data,'color',4) for x in old.color_attributes};before=protected();(H/'protected-source.json.gz').write_bytes(gzip.compress(json.dumps(before).encode(),mtime=0))
 # Transport existing authored corner normals by each changed triangle's rotation.
 # This preserves its original normal-to-face detail instead of replacing it with
 # an unrelated smooth field. Every unchanged triangle keeps exact corner normals.
 a=v[f[ids]].astype(float);b=new[f[ids]].astype(float);n0=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);n1=np.cross(b[:,1]-b[:,0],b[:,2]-b[:,0]);n0/=np.linalg.norm(n0,axis=1)[:,None];n1/=np.linalg.norm(n1,axis=1)[:,None]
 axis=np.cross(n0,n1);cos=np.clip(np.sum(n0*n1,axis=1),-1,1);assert np.all(cos>0)
 cn=original.reshape(-1,3,3)[ids].astype(float);k=axis[:,None,:];rot=cn+np.cross(k,cn)+np.cross(k,np.cross(k,cn))/(1+cos[:,None,None]);rot/=np.linalg.norm(rot,axis=2)[:,:,None]
 desired=raw.reshape(-1,3,3).copy();desired[ids]=rot.astype(np.float32);mesh=old.copy();mesh.name='SM_Island02_ArchRecess01';o.data=mesh;mesh.vertices.foreach_set('co',new.reshape(-1));mesh.attributes['custom_normal'].data.foreach_set('vector',desired.reshape(-1));mesh.update();bpy.context.view_layer.update()
 actual=array(mesh.corner_normals,'vector',3);fixed=np.ones(len(f),bool);fixed[ids]=False;assert np.array_equal(actual.reshape(-1,3,3)[fixed],original.reshape(-1,3,3)[fixed])
 def check():
  m=bpy.data.objects['SM_Island02_Continuous69'].data
  assert np.array_equal(array(m.vertices,'co',3),new) and np.array_equal(array(m.loops,'vertex_index',dtype=np.int32).reshape(-1,3),f) and np.array_equal(array(m.polygons,'material_index',dtype=np.int32),mat) and np.array_equal(array(m.corner_normals,'vector',3),actual)
  assert all(np.array_equal(array(x.data,'uv',2),uvs[x.name]) for x in m.uv_layers) and all(np.array_equal(array(x.data,'color',4),colors[x.name]) for x in m.color_attributes);assert protected()==before
 check();bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(TARGET),compress=True,check_existing=False);bpy.ops.wm.open_mainfile(filepath=str(TARGET),use_scripts=False,load_ui=False);check()
 r=dict(result='ARCH_RECESS_SOURCE_SAVED_REOPENED',pid=os.getpid(),source=str(TARGET),sha256=sha(TARGET),parent_sha256=BASE,changed_vertices=len(q['changed_vertices']),affected_faces=len(ids),maximum_face_rotation_degrees=float(np.degrees(np.arccos(cos)).max()),other_objects_exact=len(before),uv_colors_roles_topology_z_exact=True,unaffected_corner_normals_exact=True,source_clean=not bpy.data.is_dirty,native_accepted=False,whole_goal_accepted=False);write('source-manifest.json',r);return r
def close():
 assert not bpy.data.is_dirty;r=dict(result='ARCH_RECESS_SOURCE_CLOSED',pid=os.getpid(),file=bpy.data.filepath);write('source-closed.json',r)
 from bl_ext.user_default.mcp import mcp_to_blender_server
 mcp_to_blender_server.stop();return r
