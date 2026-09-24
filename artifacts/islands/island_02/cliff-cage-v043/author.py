"""Save and reopen the paired fractured cliff candidate through Blender MCP."""
from pathlib import Path
import bpy,numpy as np,json,runpy,hashlib,traceback,os
H=Path(__file__).parent;S=H.with_name('cliff-cage-v038')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n')
def run():
 source=S/'DriftwoodCove_CliffCage.blend';target=H/source.name;q=json.loads((H/'config.json').read_text());assert not target.exists() and not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==source.resolve()
 assert sha(source)==q['immediate_parent_sha256']==json.loads((H/'source-inspection.json').read_text())['source_sha256']
 G=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'));a=G['array']
 def snapshot():
  cache={};out={}
  for o in bpy.data.objects:
   key=o.data.as_pointer()
   if key not in cache:cache[key]=G['signature'](o)
   out[o.name]=dict(cache[key],matrix=[list(r) for r in o.matrix_world])
  return json.loads(json.dumps(out))
 before=snapshot();assert before==json.loads((S/'source-readback.json').read_text());records=[]
 try:
  rows,report=runpy.run_path(str(H/'ridge-build.py'))['build']()
  for d,smooth,r in rows:
   rotations=[];probe=json.loads((H/'normal-probe.json').read_text());assert probe['source_sha256']==sha(source)
   for entry in probe['records']:
    if entry['name']!=r['name']:continue
    i=entry['face'];rotation=entry['rotation'];assert d['triangles'][i].tolist()==entry['vertices'] and d['blender_vertices_m'][d['triangles'][i]].tolist()==entry['positions']
    assert entry['tests'][rotation]['error_degrees']<.1
    d['triangles'][i]=np.roll(d['triangles'][i],-rotation);d['uv'][i]=np.roll(d['uv'][i],-rotation,axis=0);rotations.append([i,rotation])
   d['normal42_corner_rotations']=np.array(rotations,dtype=np.int32).reshape(-1,2)
   name=r['name'];o=bpy.data.objects[name];old=o.data;v=d['blender_vertices_m'];f=d['triangles'];mesh=bpy.data.meshes.new(old.name+'_CoherentStrata43')
   mesh.from_pydata(v.tolist(),[],f.tolist());mesh.update()
   for mat in old.materials:mesh.materials.append(mat)
   mesh.uv_layers.new(name=old.uv_layers.active.name).data.foreach_set('uv',d['uv'].ravel());mesh.polygons.foreach_set('material_index',d['roles']);mesh.polygons.foreach_set('use_smooth',smooth)
   original_sharp={tuple(sorted(e.vertices)):e.use_edge_sharp for e in old.edges};edges=a(mesh.edges,'vertices',2,np.int32);mesh.edges.foreach_set('use_edge_sharp',np.array([original_sharp.get(tuple(sorted(ed)),False) for ed in edges]));mesh.update()
   xyz=v.astype(float);norm=np.cross(xyz[f[:,1]]-xyz[f[:,0]],xyz[f[:,2]]-xyz[f[:,0]]);norm/=np.linalg.norm(norm,axis=1)[:,None];ids=np.flatnonzero(~smooth);wanted=np.zeros((len(f),3,3),np.float32);wanted[ids]=norm[ids,None,:]
   mesh.normals_split_custom_set(wanted.reshape(-1,3).tolist());mesh.update();cn=a(mesh.corner_normals,'vector',3,np.float32).reshape(-1,3,3);nc=cn[ids].astype(float);nc/=np.linalg.norm(nc,axis=2)[:,:,None];err=np.degrees(np.arccos(np.clip(np.einsum('ijk,ik->ij',nc,norm[ids]),-1,1)))
   write(H/(name+'-normal-diagnostic.json'),dict(maximum_error_degrees=float(err.max()),flat_faces=len(ids),failed_faces=ids[err.max(1)>=.1].tolist()))
   assert err.max()<.1,(name,float(err.max()))
   capcount=int(d['common_cap_face_count']);ids=ids[ids<len(f)-capcount];d.update(corner_normals_blender=cn,explicit_flat_normal_faces=ids);o.data=mesh
   if old.users==0:bpy.data.meshes.remove(old)
   np.savez_compressed(H/(name+'.npz'),**d);maximum=float(np.linalg.norm(v-d['before_vertices'],axis=1).max());assert maximum<q['maximum_displacement_m']
   records.append(dict(r,changed=True,changed_from_immediate_parent=True,maximum_displacement_m=maximum,normal_correction=dict(explicit_flat_faces=len(ids),maximum_geometric_normal_error_degrees=float(err.max()),scope='Rebuilt geometric flat normals with unchanged0.1degree guard'),common_cap_triangles=capcount))
  names={r['name'] for r in records};after=snapshot();assert all(before[n]==after[n] for n in before if n not in names) and all(before[n]['matrix']==after[n]['matrix'] for n in before) and len(after)==840
  bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True);bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False);assert snapshot()==after and not bpy.data.is_dirty and sha(source)==q['immediate_parent_sha256']
  write(H/'source-before.json',json.loads((S/'source-before.json').read_text()));write(H/'source-readback.json',after)
  result=dict(result='COHERENT_STRATA_CANDIDATE_SAVED_REOPENED',pid=os.getpid(),source=str(target),source_sha256=sha(target),parent_sha256=q['source_sha256'],immediate_parent_source=str(source),immediate_parent_sha256=sha(source),records=records,objects=840,plants=822,unchanged_objects=838,unchanged_objects_relative_to_immediate_parent=838,changed_record_scope='Both04/05 use41 wall-only field, bounded edge refinement and exact paired reconstructed cap',all822_plants_exact=True,all840_poses_exact=True,arch_and_shore_exact=True,retained=False,full_AAA_complete=False)
  write(H/'manifest.json',result);return result
 except Exception:
  write(H/'author-failure.json',dict(error=traceback.format_exc(),records=records));bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False);raise
