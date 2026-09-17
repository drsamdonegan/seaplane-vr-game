"""Save the reviewed48 local remesh as a complete, provenance-preserving source49."""
from pathlib import Path
import bpy,numpy as np,json,runpy,hashlib,traceback,os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;S=H.with_name('cliff-cage-v047');T=H.with_name('cliff-cage-v048')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(name,data):(H/name).write_text(json.dumps(data,indent=2)+'\n')
def cross(a,b):return a[...,0]*b[...,1]-a[...,1]*b[...,0]
def run():
 source=S/'DriftwoodCove_CliffCage.blend';target=H/source.name;q=json.loads((H/'config.json').read_text());assert not target.exists() and not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==source.resolve();assert sha(source)==q['immediate_parent_sha256']==json.loads((H/'source-inspection.json').read_text())['source_sha256']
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
  for sector in ('04','05'):
   name='SM_Island02_Sector_'+sector;old=np.load(S/(name+'.npz'));p=T/('remesh-'+name+'.npz');npath=T/('remesh-'+name+'.npz');assert sha(p)==q['remesh49']['study_inputs'][p.name] and sha(npath)==q['remesh49']['study_inputs'][npath.name];study=np.load(p);shading=np.load(npath);v=study['vertices'];of=old['triangles'];ov=old['blender_vertices_m'];nf=study['new_faces'];selected=study['selected_old_faces'];parents=study['new_vertex_source_faces'];w=study['new_vertex_barycentric'];capcount=int(old['common_cap_face_count']);mask=np.ones(len(of),bool);mask[selected]=False;mask[-capcount:]=False;kept=np.flatnonzero(mask);caps=np.arange(len(of)-capcount,len(of));f=np.vstack([of[kept],nf,of[caps]]).astype(np.int32);newids=np.arange(len(kept),len(kept)+len(nf));unchanged=np.r_[kept,caps];targetids=np.r_[np.arange(len(kept)),np.arange(len(f)-capcount,len(f))]
   assert np.array_equal(v[:len(ov)],ov);d={k:old[k] for k in ['before_triangles','original_vertex_count','common_cap_vertex_ids','common_cap_face_count','cap_boundary_count']}
   for key in ['before_vertices','stable_chart','top_values','parent29_surface_vertices']:
    if key=='parent29_surface_vertices' and key not in old:continue
    prior=old[key];vals=prior[of[parents]];interp=np.einsum('ij,ijk->ik',w,vals) if prior.ndim==2 else np.einsum('ij,ij->i',w,vals);d[key]=np.concatenate([prior,interp])
   # The old wall has real per-corner UV seams (48.05 units at a shared vertex),
   # so collapsing it into vertex UVs is invalid. The new disk receives an explicit
   # coherent physical(-Y,Z) metre chart. Every retained old UV corner stays exact.
   # Production limestone is world-projected; it does not consume this UV channel.
   newuv=np.stack([-v[nf,1],v[nf,2]],axis=2).astype(np.float32);uv=np.concatenate([old['uv'][kept],newuv,old['uv'][caps]])
   coords=np.c_[-ov[:,1],ov[:,2]].astype(float);used,inv=np.unique(of[selected],return_inverse=True);centre=coords[used].mean(0);tree=BVHTree.FromPolygons([Vector((p[0]-centre[0],p[1]-centre[1],0)) for p in coords[used]],inv.reshape(-1,3).tolist(),all_triangles=True);faceparents=[]
   for point in v[nf].astype(float).mean(1):
    loc,_,index,distance=tree.ray_cast(Vector((-point[1]-centre[0],point[2]-centre[1],1)),Vector((0,0,-1)),2)
    if loc is None:loc,_,index,distance=tree.find_nearest(Vector((-point[1]-centre[0],point[2]-centre[1],0)));assert loc is not None and distance<2e-5
    faceparents.append(selected[index])
   faceparents=np.array(faceparents);roles=np.concatenate([old['roles'][kept],old['roles'][faceparents],old['roles'][caps]]);pf=np.concatenate([old['parent_faces'][kept],old['parent_faces'][faceparents],old['parent_faces'][caps]])
   o=bpy.data.objects[name];previous=o.data;prior_smooth=a(previous.polygons,'use_smooth',1,bool);smooth=np.r_[prior_smooth[kept],np.ones(len(nf),bool),prior_smooth[caps]];mesh=bpy.data.meshes.new(previous.name+'_LayerAligned49');mesh.from_pydata(v.tolist(),[],f.tolist());mesh.update()
   for material in previous.materials:mesh.materials.append(material)
   mesh.uv_layers.new(name=previous.uv_layers.active.name).data.foreach_set('uv',uv.ravel());mesh.polygons.foreach_set('material_index',roles);mesh.polygons.foreach_set('use_smooth',smooth);sharp={tuple(sorted(e.vertices)):e.use_edge_sharp for e in previous.edges};mesh.edges.foreach_set('use_edge_sharp',np.array([sharp.get(tuple(sorted(e.vertices)),False) for e in mesh.edges]));mesh.update()
   xyz=v[f].astype(float);gn=np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]);gn/=np.linalg.norm(gn,axis=1)[:,None];wanted=np.zeros((len(f),3,3),np.float32);wanted[targetids]=old['corner_normals_blender'][unchanged];flat=np.flatnonzero(~smooth);wanted[flat]=gn[flat,None,:];wanted[newids]=shading['intended_corner_normals'][-len(nf):];sharp,fan_edges=runpy.run_path(str(H/'explicit-fans.py'))['edges'](f,wanted,sharp);mesh.edges.foreach_set('use_edge_sharp',np.array([sharp.get(tuple(sorted(e.vertices)),False) for e in mesh.edges]));mesh.update();mesh.normals_split_custom_set(wanted.reshape(-1,3).tolist());mesh.update();cn=a(mesh.corner_normals,'vector',3,np.float32).reshape(-1,3,3);normalized=cn.astype(float);normalized/=np.linalg.norm(normalized,axis=2)[:,:,None];fe=np.degrees(np.arccos(np.clip(np.einsum('ijk,ik->ij',normalized[flat],gn[flat]),-1,1)));want= wanted[newids].astype(float);want/=np.linalg.norm(want,axis=2)[:,:,None];se=np.degrees(np.arccos(np.clip(np.einsum('ijk,ijk->ij',normalized[newids],want),-1,1)))
   bad=newids[se.max(1)>=.1];details=[]
   auto=np.empty(len(f)*3,np.float32);mesh.polygons.foreach_get('normal',auto);auto=auto.reshape(-1,3)
   for fi in bad:
    corners=[]
    for ci,vi in enumerate(f[fi]):
     incident=np.argwhere(f==vi);corners.append(dict(vertex=int(vi),corners=[dict(face=int(ff),corner=int(cc),target=wanted[ff,cc].tolist(),actual=cn[ff,cc].tolist(),geometric=gn[ff].tolist()) for ff,cc in incident]))
    details.append(dict(face=int(fi),errors=se[fi-newids[0]].tolist(),intended=wanted[fi].tolist(),actual=cn[fi].tolist(),geometric=gn[fi].tolist(),blender_face_normal=auto[fi].tolist(),corners=corners))
   write('encoding-isolation.json',dict(details=details))
   raise RuntimeError('Diagnostic captured; restore parent')
   write(name+'-normal-diagnostic.json',dict(flat_maximum_degrees=float(fe.max()),smooth_intended_maximum_degrees=float(se.max()),failed_flat_faces=flat[fe.max(1)>=.1].tolist(),failed_smooth_faces=newids[se.max(1)>=.1].tolist(),precision_correction=correction,explicit_normal_fan_edges=fan_edges));assert fe.max()<.1 and se.max()<.1,(name,float(fe.max()),float(se.max()))
   d.update(blender_vertices_m=v,triangles=f,roles=roles,parent_faces=pf,uv=uv,corner_normals_blender=cn,explicit_flat_normal_faces=flat[flat<len(f)-capcount],deliberately_smooth_normal_faces=newids,intended_smooth_corner_normals=wanted[newids],remesh49_source_vertex_count=np.array(len(ov)),remesh49_new_vertices=np.arange(len(ov),len(v)),remesh49_removed_source_faces=selected,remesh49_vertex_source_faces=parents,remesh49_vertex_source_barycentric=w,remesh49_new_faces=newids,remesh49_face_source_faces=faceparents,remesh49_unchanged_source_faces=unchanged,remesh49_unchanged_result_faces=targetids,remesh49_boundary_vertices=study['boundary_vertices'])
   d['normal49_corner_rotations']=np.array(correction['corner_rotations'],np.int32).reshape(-1,2);o.data=mesh
   if previous.users==0:bpy.data.meshes.remove(previous)
   np.savez_compressed(H/(name+'.npz'),**d);records.append(dict(name=name,changed=True,vertices=len(v),triangles=len(f),removed_faces=len(selected),new_faces=len(nf),new_vertices=len(v)-len(ov),new_uv_projection='physical(-BlenderY,Z),1UVunit=1metre; retained original corners exact',maximum_displacement_m=float(np.linalg.norm(v-d['before_vertices'],axis=1).max()),flat_normal_error_degrees=float(fe.max()),smooth_intended_normal_error_degrees=float(se.max())))
  after=snapshot();names={r['name'] for r in records};assert len(after)==840 and all(before[n]==after[n] for n in before if n not in names) and all(before[n]['matrix']==after[n]['matrix'] for n in before)
  bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True);bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty and snapshot()==after and sha(source)==q['immediate_parent_sha256'];write('source-before.json',before);write('source-readback.json',after);r=dict(result='LAYER_ALIGNED49_SAVED_REOPENED',pid=os.getpid(),source=str(target),source_sha256=sha(target),immediate_parent_source=str(source),immediate_parent_sha256=sha(source),records=records,objects=840,plants=822,all822_plants_exact=True,all840_poses_exact=True,unchanged_objects=838,retained=False,full_AAA_complete=False);write('manifest.json',r);return r
 except Exception:
  write('author-failure.json',dict(error=traceback.format_exc(),records=records));bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False);raise
