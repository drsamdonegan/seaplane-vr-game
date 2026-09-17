"""Save a reviewed46 profile on45 topology with unchanged attributes and bounded normals."""
from pathlib import Path
import bpy,numpy as np,json,runpy,hashlib,os,traceback
H=Path(__file__).parent;S=H.with_name('cliff-cage-v045');T=H.with_name('cliff-cage-v046')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(name,x):(H/name).write_text(json.dumps(x,indent=2)+'\n')
def unit(x):return x/np.linalg.norm(x,axis=-1)[...,None]
def error(a,b):return np.degrees(np.arccos(np.clip(np.einsum('...i,...i->...',unit(a.astype(float)),unit(b.astype(float))),-1,1)))
def run():
 q=json.loads((H/'config.json').read_text());source=S/q['candidate'];target=H/q['candidate'];assert not target.exists() and Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty and sha(source)==q['immediate_parent_sha256'];G=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'));a=G['array']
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
   name='SM_Island02_Sector_'+sector;p=T/(q['profile_variant']+'-'+name+'.npz');assert sha(p)==q['profile_inputs'][p.name];study=np.load(p);old=np.load(S/(name+'.npz'));d={k:old[k] for k in old.files};v=study['vertices'];f=study['triangles'];selected=study['modified_face_ids'];ids=study['modified_vertex_ids'];assert np.array_equal(f,d['triangles']) and np.array_equal(v[:,1:],d['blender_vertices_m'][:,1:]);unchanged=np.ones(len(v),bool);unchanged[ids]=False;assert np.array_equal(v[unchanged],d['blender_vertices_m'][unchanged]);o=bpy.data.objects[name];previous=o.data;mesh=previous.copy();mesh.name=name+'_ContinuousBeds47';mesh.vertices.foreach_set('co',v.ravel());mesh.update();wanted=study['intended_corner_normals'].copy();flat=d['explicit_flat_normal_faces'];xyz=v[f].astype(float);gn=unit(np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]));wanted[flat]=gn[flat,None,:];sharp={tuple(sorted(e.vertices)):e.use_edge_sharp for e in previous.edges};sharp,fanproof=runpy.run_path(str(T/'explicit-fans.py'))['edges'](f,wanted,sharp);mesh.edges.foreach_set('use_edge_sharp',np.array([sharp.get(tuple(sorted(e.vertices)),False) for e in mesh.edges]));mesh.update()
   # Calibrate the encoder input if its quantized basis introduces measurable error.
   # The intended target stays fixed; every iteration is checked against that target.
   encoded_input=wanted.astype(float).copy();history=[];best=None
   for iteration in range(9):
    mesh.normals_split_custom_set(unit(encoded_input).reshape(-1,3).tolist());mesh.update();cn=a(mesh.corner_normals,'vector',3,np.float32).reshape(-1,3,3);se=error(cn[selected],wanted[selected]);fe=error(cn[flat],gn[flat,None,:]);maximum=max(float(se.max()),float(fe.max()));history.append(dict(iteration=iteration,smooth_error_degrees=float(se.max()),flat_error_degrees=float(fe.max())))
    if best is None or maximum<best[0]:best=(maximum,encoded_input.copy(),cn.copy())
    if maximum<.1:break
    encoded_input+=wanted-unit(cn.astype(float))
   write(name+'-normal-diagnostic.json',dict(history=history,best_maximum_degrees=best[0],fan_edges=fanproof,target_unchanged=True));assert maximum<.1,(name,history)
   deviation=error(wanted[selected],gn[selected,None,:]);assert deviation.max()<25.0001;o.data=mesh
   if previous.users==0:bpy.data.meshes.remove(previous)
   d.update(blender_vertices_m=v,corner_normals_blender=cn,intended_smooth_corner_normals=wanted[selected],profile47_modified_vertices=ids,profile47_modified_faces=selected);np.savez_compressed(H/(name+'.npz'),**d);records.append(dict(name=name,changed=True,vertices=len(v),triangles=len(f),modified_vertices=len(ids),maximum_x_change_from45_m=float(abs(v[:,0]-old['blender_vertices_m'][:,0]).max()),maximum_displacement_m=float(np.linalg.norm(v-d['before_vertices'],axis=1).max()),flat_normal_error_degrees=float(fe.max()),smooth_intended_normal_error_degrees=float(se.max()),maximum_intended_face_deviation_degrees=float(deviation.max())))
  after=snapshot();names={r['name'] for r in records};assert len(after)==840 and all(before[n]==after[n] for n in before if n not in names) and all(before[n]['matrix']==after[n]['matrix'] for n in before);bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True);bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty and snapshot()==after and sha(source)==q['immediate_parent_sha256'];write('source-before.json',before);write('source-readback.json',after);r=dict(result='CONTINUOUS_PROFILE47_SAVED_REOPENED',pid=os.getpid(),source=str(target),source_sha256=sha(target),immediate_parent_source=str(source),immediate_parent_sha256=sha(source),profile_variant=q['profile_variant'],records=records,objects=840,plants=822,all822_plants_exact=True,all840_poses_exact=True,unchanged_objects=838,retained=False,full_AAA_complete=False);write('manifest.json',r);return r
 except Exception:
  write('author-failure.json',dict(error=traceback.format_exc(),records=records));bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False);raise
