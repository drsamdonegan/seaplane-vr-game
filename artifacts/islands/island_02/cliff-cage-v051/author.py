"""Save the reviewed bounded50 collar study with exact49 topology and source attributes."""
from pathlib import Path
import bpy,numpy as np,json,runpy,hashlib,os,traceback
H=Path(__file__).parent;S=H.with_name('cliff-cage-v049');T=H.with_name('cliff-cage-v050')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(name,x):(H/name).write_text(json.dumps(x,indent=2)+'\n')
def unit(x):return x/np.linalg.norm(x,axis=-1)[...,None]
def error(a,b):return np.degrees(np.arccos(np.clip(np.einsum('...i,...i->...',unit(a.astype(float)),unit(b.astype(float))),-1,1)))
def run():
 q=json.loads((H/'config.json').read_text());source=S/q['candidate'];target=H/q['candidate'];assert not target.exists() and Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty and sha(source)==q['immediate_parent_sha256'];review=json.loads((T/'collared-source-review.json').read_text());assert review['result']=='COLLARED50_SOURCE_STUDY_PASS' and review['root_count']==822 and not review['failed_roots'] and not review['proper_intersections'];G=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'));a=G['array']
 def snapshot():
  cache={};out={}
  for o in bpy.data.objects:
   key=o.data.as_pointer()
   if key not in cache:cache[key]=G['signature'](o)
   out[o.name]=dict(cache[key],matrix=[list(r) for r in o.matrix_world])
  return json.loads(json.dumps(out))
 before=snapshot();assert before==json.loads((S/'source-readback.json').read_text());records=[]
 try:
  for sector in ('04','05'):
   name='SM_Island02_Sector_'+sector;p=T/('collared-'+name+'.npz');assert sha(p)==q['profile51']['study_inputs'][p.name];study=np.load(p);old=np.load(S/(name+'.npz'));d={k:old[k] for k in old.files};v=study['vertices'];f=study['triangles'];ids=study['modified_vertex_ids'];assert np.array_equal(f,d['triangles']) and np.array_equal(v[:,1:],d['blender_vertices_m'][:,1:]);unchanged=np.ones(len(v),bool);unchanged[ids]=False;assert np.array_equal(v[unchanged],d['blender_vertices_m'][unchanged]);count=int(d['common_cap_face_count']);assert np.array_equal(v[np.unique(f[-count:])],old['blender_vertices_m'][np.unique(f[-count:])]);o=bpy.data.objects[name];previous=o.data;mesh=previous.copy();mesh.name=name+'_LowerBlend51';mesh.vertices.foreach_set('co',v.ravel());mesh.polygons.foreach_set('use_smooth',study['use_smooth']);mesh.update();wanted=study['intended_corner_normals'].copy();attr=mesh.attributes.get('custom_normal')
   if attr:mesh.attributes.remove(attr)
   attr=mesh.attributes.new('custom_normal','FLOAT_VECTOR','CORNER');attr.data.foreach_set('vector',unit(wanted.astype(float)).astype(np.float32).ravel());mesh.update();cn=a(mesh.corner_normals,'vector',3,np.float32).reshape(-1,3,3);encoding=error(cn,wanted);assert encoding.max()<.1
   smooth=study['normal_smooth_faces'];smooth=smooth[smooth<len(f)-count];flat=study['normal_flat_faces'];flat=flat[flat<len(f)-count];xyz=v[f].astype(float);gn=unit(np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]));deviation=error(wanted[smooth],gn[smooth,None,:]);assert deviation.max()<25.0001 and np.linalg.norm(v-d['before_vertices'],axis=1).max()<q['maximum_displacement_m'];o.data=mesh
   if previous.users==0:bpy.data.meshes.remove(previous)
   d.update(blender_vertices_m=v,corner_normals_blender=cn,explicit_flat_normal_faces=flat,deliberately_smooth_normal_faces=smooth,intended_smooth_corner_normals=wanted[smooth],profile51_modified_vertices=ids,profile51_modified_faces=study['modified_face_ids']);np.savez_compressed(H/(name+'.npz'),**d);records.append(dict(name=name,changed=True,vertices=len(v),triangles=len(f),modified_vertices=len(ids),maximum_x_change_from49_m=float(abs(v[:,0]-old['blender_vertices_m'][:,0]).max()),maximum_displacement_m=float(np.linalg.norm(v-d['before_vertices'],axis=1).max()),maximum_normal_encoding_error_degrees=float(encoding.max()),maximum_intended_face_deviation_degrees=float(deviation.max()),topology_and_all_yz_exact=True,paired_cap_positions_exact=True))
  after=snapshot();names={r['name'] for r in records};assert len(after)==840 and all(before[n]==after[n] for n in before if n not in names) and all(before[n]['matrix']==after[n]['matrix'] for n in before);bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True);bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty and snapshot()==after and sha(source)==q['immediate_parent_sha256'];write('source-before.json',before);write('source-readback.json',after);r=dict(result='LOWER_BLEND51_SAVED_REOPENED',pid=os.getpid(),source=str(target),source_sha256=sha(target),immediate_parent_source=str(source),immediate_parent_sha256=sha(source),records=records,objects=840,plants=822,all822_plants_exact=True,all840_poses_exact=True,unchanged_objects=838,retained=False,full_AAA_complete=False);write('manifest.json',r);return r
 except Exception:
  write('author-failure.json',dict(error=traceback.format_exc(),records=records));bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False);raise
