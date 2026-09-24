"""Fit added tree foot meshes with the existing analytic root method, official Blender MCP."""
from pathlib import Path
import bpy,numpy as np,json,runpy,hashlib,os,time
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;OLD=H.with_name('root-contact-v001');TARGET=H/'DriftwoodCove_CanopyFill02.blend'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(n,d):(H/n).write_text(json.dumps(d,indent=2)+'\n')
def arr(col,key,n,dtype=np.float32):
 a=np.empty(len(col)*n,dtype);col.foreach_get(key,a);return a.reshape(-1,n)
def run():
 start=time.monotonic();source=read(H/'source-manifest.json');assert sha(source['source'])==source['source_sha256'];assert not TARGET.exists()
 bpy.ops.wm.open_mainfile(filepath=source['source'],use_scripts=False,load_ui=False)
 F=runpy.run_path(str(OLD/'smooth-fit.py'));parity=runpy.run_path(str(OLD/'propose-all.py'))['parity'];tree=BVHTree.FromObject(bpy.data.objects['SM_Island02_Continuous69'],bpy.context.evaluated_depsgraph_get());types={};rows=[];failures=[];all_samples=0
 excluded=read(H/'root-config.json')['excluded_added_placement_ids']
 for placement in source['placements']:
  if placement['index'] in excluded:continue
  i=placement['index'];o=bpy.data.objects['CanopyFill01_%04d'%i];assert not o.modifiers;key=o.data.name
  if key not in types:
   m=o.data;v=arr(m.vertices,'co',3);m.calc_loop_triangles();f=arr(m.loop_triangles,'vertices',3,np.int32);xyz=v[f];level=.03;cross=(xyz[:,:,2].min(1)<level)&(xyz[:,:,2].max(1)>level);segments=[]
   for tri in xyz[cross]:
    points=[]
    for a,b in [(0,1),(1,2),(2,0)]:
     if (tri[a,2]<level)!=(tri[b,2]<level):points.append(tri[a]+(tri[b]-tri[a])*((level-tri[a,2])/(tri[b,2]-tri[a,2])))
    if len(points)==2:segments.append(points)
   assert segments;types[key]=dict(segments=np.asarray(segments),lower=v[v[:,2]<=level],v=v,faces=f[(v[f,2]<.65).any(1)])
  proto=types[key];M=np.asarray(o.matrix_world);samples=[]
  for a,b in proto['segments']:
   world_length=np.linalg.norm(M[:3,:3]@(b-a));samples.extend(np.linspace(a,b,max(2,int(np.ceil(world_length/.05))+1)))
  samples.extend(proto['lower']);samples=np.asarray(samples);row=F['choose'](None,samples,M,tree);row.update(index=i,name=o.name,variant=placement['variant'],samples=len(samples));all_samples+=len(samples)
  if row.get('rejected'):failures.append(dict(index=i,reason='No root fit'));rows.append(row);continue
  target=F['deform'](samples,row['shrink'],row['depth_local_m'])@M[:3,:3].T+M[:3,3];bad=[]
  if row['trials']:
   for j,p in enumerate(target):
    if not parity(tree,p,(.191,-.311,1)) and not all(parity(tree,p,d) for d in [(1,.371,.237),(-.263,1,.149)]):bad.append(j)
   if bad:failures.append(dict(index=i,reason='Outside terrain',sample_indices=bad))
  v=proto['v'];f=proto['faces'];v2=F['deform'](v,row['shrink'],row['depth_local_m']);area=lambda vv:np.linalg.norm(np.cross(vv[f[:,1]]-vv[f[:,0]],vv[f[:,2]]-vv[f[:,0]]),axis=1);assert not ((area(v)>1e-10)&(area(v2)<=1e-10)).any()
  assert np.array_equal(v[v[:,2]>=.65],v2[v[:,2]>=.65]);row.update(outside_samples=len(bad),new_degenerate_faces=0,upper_vertices_exact=True,width_delta=row['shrink']-1,depth_local_cm=row['depth_local_m']*100);rows.append(row)
  if i%20==0:write('root-progress.json',dict(processed=i+1,pid=os.getpid(),seconds=time.monotonic()-start,failures=len(failures)))
 report=dict(result='ADDED_ROOT_FOOTPRINTS_INSPECTED',pid=os.getpid(),plants=len(rows),samples=all_samples,changed=sum(r.get('trials',0)>0 for r in rows),failures=failures,rows=rows,elapsed_seconds=time.monotonic()-start,method_config=read(OLD/'smooth-config.json'),source_unchanged=not bpy.data.is_dirty)
 write('root-proposal.json',report);assert not failures,failures
 g,sid,did=runpy.run_path(str(OLD/'author-source.py'))['group']();checks=[]
 for row in rows:
  if not row['trials']:continue
  o=bpy.data.objects[row['name']];mod=o.modifiers.new('CanopyFill02 root contact','NODES');mod.show_viewport=False;mod.show_render=True;mod.node_group=g;getattr(mod.properties.inputs,sid).value=row['shrink'];getattr(mod.properties.inputs,did).value=row['depth_local_m'];o['root_width_delta']=row['width_delta'];o['root_depth_local_cm']=row['depth_local_cm']
 for index in sorted(set([4,7]+[r['index'] for r in rows if r['trials']][:3])):
  row=rows[index];o=bpy.data.objects[row['name']]
  if not row['trials']:continue
  v=arr(o.data.vertices,'co',3);loops=arr(o.data.loops,'vertex_index',1,np.int32).ravel();n=arr(o.data.corner_normals,'vector',3);expected=F['deform'](v,row['shrink'],row['depth_local_m']);nn=F['normals'](v,loops,n,row['shrink'],row['depth_local_m']);o.modifiers[0].show_viewport=True;bpy.context.view_layer.update();evalobj=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=evalobj.to_mesh()
  try:
   err=float(np.abs(arr(m.vertices,'co',3)-expected).max());ne=float(np.linalg.norm(arr(m.corner_normals,'vector',3)-nn,axis=1).max());assert err<2e-5 and ne<2e-4,(index,err,ne);checks.append(dict(index=index,position_error_m=err,normal_vector_error=ne))
  finally:evalobj.to_mesh_clear();o.modifiers[0].show_viewport=False;bpy.context.view_layer.update()
 for index in excluded:bpy.data.objects.remove(bpy.data.objects['CanopyFill01_%04d'%index],do_unlink=True)
 bpy.ops.wm.save_as_mainfile(filepath=str(TARGET),compress=True)
 bpy.ops.wm.open_mainfile(filepath=str(TARGET),use_scripts=False,load_ui=False)
 for row in rows:
  o=bpy.data.objects[row['name']]
  if row['trials']:
   assert len(o.modifiers)==1 and o.modifiers[0].show_render and not o.modifiers[0].show_viewport;assert abs(o['root_width_delta']-row['width_delta'])<1e-8 and abs(o['root_depth_local_cm']-row['depth_local_cm'])<1e-8
 assert not bpy.data.is_dirty and sha(source['source'])==source['source_sha256']
 for path,digest in source['linked_dependencies'].items():assert sha(path)==digest
 roots={r['index']:r for r in rows};placements=[dict(p,root_width_delta=roots[p['index']]['width_delta'],root_depth_local_cm=roots[p['index']]['depth_local_cm']) for p in source['placements'] if p['index'] not in excluded]
 record=dict(result='CANOPY_FILL02_ROOT_SOURCE_SAVED_REOPENED',pid=os.getpid(),source=str(TARGET),source_sha256=sha(TARGET),prior_source_sha256=source['source_sha256'],added_plants=len(rows),changed_roots=report['changed'],samples=all_samples,failures=[],modifier_checks=checks,upper_geometry_and_remaining_poses_preserved=True,excluded_added_placement_ids=excluded,linked_dependencies=source['linked_dependencies'],config_sha256=source['config_sha256'],root_config_sha256=sha(H/'root-config.json'),placements=placements,native_verified=False,elapsed_seconds=time.monotonic()-start);write('root-source-manifest.json',record);return {k:v for k,v in record.items() if k not in ('placements','linked_dependencies')}
