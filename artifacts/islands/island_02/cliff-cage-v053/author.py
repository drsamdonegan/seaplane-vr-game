"""Persist a reviewed adaptive wall with explicit immediate-parent lineage."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,runpy,os,traceback
H=Path(__file__).parent;S=H.with_name('cliff-cage-v051');T=H.with_name('cliff-cage-v052')
def sha(p):
 with p.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
def write(name,x):(H/name).write_text(json.dumps(x,indent=2)+'\n')
def unit(x):return x/np.linalg.norm(x,axis=-1)[...,None]
def interpolate_vertices(prior,edges):
 out=np.empty((len(prior)+len(edges),)+prior.shape[1:],prior.dtype);out[:len(prior)]=prior
 for i,(a,b) in enumerate(edges):
  assert max(a,b)<len(prior)+i
  out[len(prior)+i]=(out[a].astype(float)+out[b].astype(float))*.5
 return out
def run():
 q=json.loads((H/'config.json').read_text());source=S/q['candidate'];target=H/q['candidate']
 assert not target.exists() and not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==source.resolve() and sha(source)==q['immediate_parent_sha256']
 review=json.loads((T/'exterior-preview-review.json').read_text());assert review['result']=='EXTERIOR52_SHADED_ROOTS_PREVIEW_PASS' and review['root_count']==822 and not review['failed_roots']
 assert json.loads((T/'paired-exterior-review.json').read_text())['result']=='PAIRED_EXTERIOR52_PASS'
 G=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'));array=G['array'];closure=runpy.run_path(str(H/'shared-closure.py'))
 def snapshot():
  cache={};out={}
  for o in bpy.data.objects:
   key=o.data.as_pointer()
   if key not in cache:cache[key]=G['signature'](o)
   out[o.name]=dict(cache[key],matrix=[list(r) for r in o.matrix_world])
  return json.loads(json.dumps(out))
 before=snapshot();assert before==json.loads((S/'source-readback.json').read_text());records=[]
 try:
  for sector in ['04','05']:
   name='SM_Island02_Sector_'+sector;old=np.load(S/(name+'.npz'));path=T/('exterior-'+name+'.npz');shading=T/('exterior-shaded-'+name+'.npz');assert sha(path)==q['profile53']['study_inputs'][path.name] and sha(shading)==q['profile53']['study_inputs'][shading.name];s=np.load(path);n=np.load(shading);v=s['vertices'];f=s['triangles'];parents=s['source_faces'];bary=s['source_barycentric'];edges=s['vertex_parent_edges'];capcount=int(s['common_cap_face_count']);assert capcount==0 and np.array_equal(v,n['vertices']) and np.array_equal(f,n['triangles']);roles=old['roles'][parents];uv=n['uv'];wanted=n['intended_corner_normals'];smooth=n['use_smooth']
   assert np.array_equal(s['reference_vertices'][:len(old['blender_vertices_m'])],old['blender_vertices_m'])
   d={k:old[k] for k in ['before_triangles','original_vertex_count']}
   for key in ['before_vertices','stable_chart','top_values','parent29_surface_vertices']:
    if key in old:d[key]=interpolate_vertices(old[key],edges)
   boundary=s['shared_boundary_vertex_ids'];d.update(common_cap_vertex_ids=np.empty(0,np.int32),common_cap_face_count=np.array(0),cap_boundary_count=np.array(len(boundary)),shared_boundary_vertex_ids=boundary)
   o=bpy.data.objects[name];previous=o.data;mesh=bpy.data.meshes.new(name+'_AdaptiveFoot53');mesh.from_pydata(v.tolist(),[],f.tolist());mesh.update()
   for material in previous.materials:mesh.materials.append(material)
   mesh.uv_layers.new(name=previous.uv_layers.active.name).data.foreach_set('uv',uv.ravel());mesh.polygons.foreach_set('material_index',roles);mesh.polygons.foreach_set('use_smooth',smooth);attr=mesh.attributes.new('custom_normal','FLOAT_VECTOR','CORNER');attr.data.foreach_set('vector',unit(wanted.astype(float)).astype(np.float32).ravel());mesh.update();cn=array(mesh.corner_normals,'vector',3,np.float32).reshape(-1,3,3);error=np.degrees(np.arccos(np.clip(np.einsum('ijk,ijk->ij',unit(cn.astype(float)),unit(wanted.astype(float))),-1,1)));assert error.max()<.1 and np.array_equal(cn,n['corner_normals']);o.data=mesh
   if previous.users==0:bpy.data.meshes.remove(previous)
   smoothids=n['normal_smooth_faces'];flat=n['normal_flat_faces'];displacement=np.linalg.norm(v-d['before_vertices'],axis=1)
   d.update(blender_vertices_m=v,triangles=f,parent_faces=old['parent_faces'][parents],roles=roles,uv=uv,corner_normals_blender=cn,explicit_flat_normal_faces=flat,deliberately_smooth_normal_faces=smoothids,intended_smooth_corner_normals=wanted[smoothids],adaptive53_source_faces=parents,adaptive53_source_barycentric=bary,adaptive53_vertex_parent_edges=edges,adaptive53_source_vertex_count=s['source_vertex_count'],adaptive53_reference_vertices=s['reference_vertices'])
   np.savez_compressed(H/(name+'.npz'),**d);records.append(dict(name=name,changed=True,vertices=len(v),triangles=len(f),added_vertices=len(edges),shared_cap_faces=capcount,cap_boundary_edges=len(boundary),maximum_additional_x_displacement_m=float(abs(v[:,0]-s['reference_vertices'][:,0]).max()),maximum_reference_displacement_m=float(displacement.max()),maximum_normal_encoding_error_degrees=float(error.max()),below_waterline_positions_preserved=bool(np.array_equal(v[v[:,2]<=0],s['reference_vertices'][v[:,2]<=0])),source51_vertex_count=int(s['source_vertex_count'])))
  after=snapshot();names={r['name'] for r in records};assert len(after)==840 and all(before[n]==after[n] for n in before if n not in names) and all(before[n]['matrix']==after[n]['matrix'] for n in before)
  bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True);bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty and snapshot()==after and sha(source)==q['immediate_parent_sha256'];write('source-before.json',before);write('source-readback.json',after)
  result=dict(result='PAIRED_EXTERIOR_FOOT53_SAVED_REOPENED',pid=os.getpid(),source=str(target),source_sha256=sha(target),immediate_parent_source=str(source),immediate_parent_sha256=sha(source),records=records,objects=840,plants=822,all822_plants_exact=True,all840_poses_exact=True,unchanged_objects=838,retained=False,full_AAA_complete=False,scope='Immediate-parent face/corner and vertex lineage retained. Older version-specific change-index arrays remain in immutable source51. Duplicate internal caps removed; closure applies to the exactly welded pair, not each individual chunk. Lower wall intentionally changes above waterline; native route/contact qualification remains required.')
  write('manifest.json',result);return result
 except Exception:
  write('author-failure.json',dict(error=traceback.format_exc(),records=records));bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False);raise
