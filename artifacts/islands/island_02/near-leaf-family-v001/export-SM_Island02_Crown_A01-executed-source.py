"""Variant-specific, measured leaf edge reduction through official Blender MCP."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,os,runpy,time
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
WEIGHTS=np.array([[1,0,0],[0,1,0],[0,0,1],[.5,.5,0],[0,.5,.5],[.5,0,.5],[1/3,1/3,1/3]])
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def write(p,x):Path(p).write_text(json.dumps(x,indent=2)+'\n')
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def arrays(mesh):return runpy.run_path(str(R/'scripts/game/export_new_island_crown_prototype.py'))['arrays'](mesh)
def owner():assert os.getpid()==read(R/'gates/mcp/aaa188-near-leaf-source-1/blender-mcp-process.json')['pid']
def tree(points,faces):return BVHTree.FromPolygons(points.tolist(),faces.tolist(),all_triangles=True)
def samples(points,faces):return np.einsum('sk,tkd->tsd',WEIGHTS,points[faces]).reshape(-1,3)
def boundaries():
 owner();assert not bpy.data.is_dirty
 parent=H.with_name('crown-prototype-v002')/'DriftwoodCove_DenseCrown.blend';assert sha(parent)=='a93791d8b7a27574cb23a03e37a370948981e4ad23c1decf8d72640b1a210c71'
 bpy.ops.wm.open_mainfile(filepath=str(parent),use_scripts=False,load_ui=False);mesh=bpy.data.objects['SM_Island02_Crown_A'].data
 polygons=[p for p in mesh.polygons if p.material_index==1];ids=np.concatenate([list(p.vertices) for p in polygons]).astype(np.int32);offsets=np.r_[0,np.cumsum([len(p.vertices) for p in polygons])].astype(np.int32)
 assert len(polygons)==35885 and len(np.unique(ids))==len(ids)==311847
 np.savez_compressed(H/'leaf-boundaries.npz',vertex_ids=ids,offsets=offsets,source_polygon=np.array([p.index for p in polygons],np.int32))
 r=dict(result='DISJOINT_AUTHORED_LEAF_BOUNDARIES_INSPECTED',pid=os.getpid(),parent=str(parent),parent_sha256=sha(parent),components=35885,vertices=311847,unique_vertex_membership=True,sha256=sha(H/'leaf-boundaries.npz'));write(H/'boundary-inspection.json',r);return r
def load_variant(name):
 owner();spec=next(r for r in read(H/'family-inputs.json') if r['name']==name);src=Path(spec['source']);assert not bpy.data.is_dirty and sha(src)==spec['source_sha256'];bpy.ops.wm.open_mainfile(filepath=str(src),use_scripts=False,load_ui=False)
 obj=bpy.data.objects[spec['source_object']];data=arrays(obj.data);row=read(spec['source_export'])['rows'][0];p=R/row['arrays'];assert sha(p)==row['arrays_sha256'];exp=dict(np.load(p))
 assert np.array_equal(data['vertices_cm']*100,exp['vertices_cm'])
 for k in ['faces','material_indices','corner_uvs']:assert np.array_equal(data[k],exp[k]),k
 assert np.max(abs(data['corner_normals']-exp['corner_normals']))<.0001
 return spec,obj,data
def outline_error(points,keep):
 worst=0.
 for a,b in zip(keep,keep[1:]+keep[:1]):
  skipped=list(range(a+1,b if b>a else b+len(points)))
  if not skipped:continue
  q=points[np.array(skipped)%len(points)];v=points[b]-points[a];t=np.clip((q-points[a])@v/(v@v),0,1);worst=max(worst,float(np.max(np.linalg.norm(q-points[a]-t[:,None]*v,axis=1))))
 return worst
def inspect(name):
 spec,obj,data=load_variant(name);folder=H/name;folder.mkdir(exist_ok=False);b=dict(np.load(H/'leaf-boundaries.npz'));labels=np.full(len(data['vertices_cm']),-1,np.int32)
 for i in range(len(b['offsets'])-1):labels[b['vertex_ids'][b['offsets'][i]:b['offsets'][i+1]]]=i
 leaf=np.flatnonzero(data['material_indices']==1);membership=labels[data['faces'][leaf]];assert np.all(membership[:,0]>=0) and np.all(membership==membership[:,0,None]);counts=np.bincount(membership[:,0],minlength=35885);assert np.array_equal(counts,np.diff(b['offsets'])-2)
 # Triangle order/diagonals differ from the pilot on other fitted variants.
 # Membership is established from disjoint original boundary vertices, never order.
 np.savez_compressed(folder/'source-near.npz',**data);np.save(folder/'leaf-membership.npy',membership[:,0]);r=dict(result='VARIANT_SOURCE_AND_LEAF_MEMBERSHIP_INSPECTED',name=name,pid=os.getpid(),source=spec['source'],source_sha256=sha(Path(spec['source'])),source_object=obj.name,triangles=len(data['faces']),leaf_components=35885,leaf_triangles=len(leaf),disjoint_complete_membership=True);write(folder/'inspection.json',r);return r
def author(name):
 spec=next(r for r in read(H/'family-inputs.json') if r['name']==name);folder=H/name;assert read(folder/'inspection.json')['result']=='VARIANT_SOURCE_AND_LEAF_MEMBERSHIP_INSPECTED';owner();assert Path(bpy.data.filepath).resolve()==Path(spec['source']).resolve() and not bpy.data.is_dirty
 obj=bpy.data.objects[spec['source_object']];src=arrays(obj.data);old=dict(np.load(folder/'source-near.npz'));assert all(np.array_equal(src[k],old[k]) for k in src)
 boundary=dict(np.load(H/'leaf-boundaries.npz'));membership=np.load(folder/'leaf-membership.npy');leaf=np.flatnonzero(src['material_indices']==1);groups=[[] for _ in range(35885)]
 for index,label in zip(leaf,membership):groups[int(label)].append(int(index))
 wood=np.flatnonzero(src['material_indices']!=1);faces=src['faces'][wood].tolist();normals=list(src['corner_normals'][wood]);uvs=list(src['corner_uvs'][wood]);roles=src['material_indices'][wood].tolist();plans=[];started=time.perf_counter();limit=.004
 for i,indices in enumerate(groups):
  ids=boundary['vertex_ids'][boundary['offsets'][i]:boundary['offsets'][i+1]];lookup={int(v):j for j,v in enumerate(ids)};points=src['vertices_cm'][ids].astype(float);tris=np.array([[lookup[int(v)] for v in t] for t in src['faces'][indices]],dtype=int);ns=np.zeros((len(ids),3));tex=np.zeros((len(ids),2));seen=set();compatible=True
  for fi,t in zip(indices,tris):
   for corner,j in enumerate(t):
    n=src['corner_normals'][fi,corner];uv=src['corner_uvs'][fi,corner]
    if j in seen and (np.max(abs(ns[j]-n))>1e-6 or not np.array_equal(tex[j],uv)):compatible=False
    ns[j]=n;tex[j]=uv;seen.add(j)
  assert len(seen)==len(ids);keep=list(range(len(ids)));protected=set(np.argmin(points,0).tolist()+np.argmax(points,0).tolist()+np.argmin(tex,0).tolist()+np.argmax(tex,0).tolist());uv_limit=max(float(np.ptp(tex,axis=0).max())*.04,1e-8)
  if compatible:
   while len(keep)>5:
    choices=[]
    for j in keep:
     if j in protected:continue
     proposed=[k for k in keep if k!=j];error=outline_error(points,proposed)
     if error<=limit and outline_error(tex,proposed)<=uv_limit:choices.append((error,j,proposed))
    if not choices:break
    _,_,keep=min(choices,key=lambda x:(x[0],x[1]))
  wanted=[j for j in range(len(ids)) if j not in keep];keep=list(range(len(ids)));current=tris.copy();distance=0.
  if wanted:
   original_tree=tree(points,tris);original_samples=samples(points,tris);area=np.cross(tex[tris[:,1]]-tex[tris[:,0]],tex[tris[:,2]]-tex[tris[:,0]]);sign=np.sign(area.sum())
   for removed in wanted:
    place=keep.index(removed);choices=[]
    for target in [keep[place-1],keep[(place+1)%len(keep)]]:
     proposed=current.copy();proposed[proposed==removed]=target;proposed=proposed[(proposed[:,0]!=proposed[:,1])&(proposed[:,1]!=proposed[:,2])&(proposed[:,2]!=proposed[:,0])]
     area=np.cross(tex[proposed[:,1]]-tex[proposed[:,0]],tex[proposed[:,2]]-tex[proposed[:,0]])
     if not len(proposed) or np.any(area*sign<=1e-12):continue
     trial=tree(points,proposed);maximum=max(trial.find_nearest(Vector(p))[3] for p in original_samples)
     if maximum>limit:continue
     maximum=max(maximum,max(original_tree.find_nearest(Vector(p))[3] for p in samples(points,proposed)))
     if maximum<=limit:choices.append((maximum,target,proposed))
    if choices:distance,_,current=min(choices,key=lambda x:(x[0],x[1]));keep.remove(removed)
  start=len(faces)
  if len(keep)==len(ids):
   faces.extend(src['faces'][indices].tolist());normals.extend(src['corner_normals'][indices]);uvs.extend(src['corner_uvs'][indices])
  else:
   faces.extend(ids[current].tolist());normals.extend(ns[current]);uvs.extend(tex[current])
  roles.extend([1]*len(current));plans.append(dict(component=i,source_polygon=int(boundary['source_polygon'][i]),source_triangles=indices,candidate_triangles=list(range(start,len(faces))),vertices=len(ids),kept=keep,sampled_surface_error_m=distance))
  if i%4000==0:write(folder/'progress.json',dict(result='AUTHORING',component=i,seconds=time.perf_counter()-started))
 new=spec['source_object'].replace('Twig01','NearLeaf03');mesh=bpy.data.meshes.new(new);mesh.from_pydata(src['vertices_cm'].tolist(),[],faces)
 for mat in obj.data.materials:mesh.materials.append(mat)
 mesh.polygons.foreach_set('material_index',roles);mesh.polygons.foreach_set('use_smooth',np.ones(len(faces),bool));mesh.uv_layers.new(name='UVMap').data.foreach_set('uv',np.concatenate(uvs).ravel());mesh.attributes.new('custom_normal','FLOAT_VECTOR','CORNER').data.foreach_set('vector',np.concatenate(normals).ravel());mesh.update();candidate=bpy.data.objects.new(new,mesh);bpy.context.collection.objects.link(candidate);actual=arrays(mesh);nonleaf=actual['material_indices']!=1
 for k in ['faces','corner_uvs']:assert np.array_equal(actual[k][nonleaf],src[k][wood]),k
 assert np.max(abs(actual['corner_normals'][nonleaf]-src['corner_normals'][wood]))<1e-6
 xyz=src['vertices_cm'][np.unique(src['faces'])];newxyz=actual['vertices_cm'][np.unique(actual['faces'])];assert np.array_equal(xyz.min(0),newxyz.min(0)) and np.array_equal(xyz.max(0),newxyz.max(0));assert len(actual['faces'])<len(src['faces'])
 np.savez_compressed(folder/'candidate-near.npz',**actual);write(folder/'leaf-plan.json',dict(rows=plans))
 for o in list(bpy.data.objects):
  if o not in [obj,candidate]:bpy.data.objects.remove(o,do_unlink=True)
 obj.hide_render=True;candidate.hide_render=False
 for image in bpy.data.images:
  if image.source=='FILE':image.filepath=bpy.path.abspath(image.filepath)
 dest=folder/'NearLeafFamily03.blend';assert not dest.exists();bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,check_existing=False,relative_remap=False);bpy.ops.wm.open_mainfile(filepath=str(dest),use_scripts=False,load_ui=False);check=arrays(bpy.data.objects[new].data);assert all(np.array_equal(actual[k],check[k]) for k in actual);assert sha(Path(spec['source']))==spec['source_sha256']
 coords=newxyz*[100,-100,100];row=dict(name=new,replaces=spec['source_object'],lod=0,triangles=len(actual['faces']),materials=[m.name for m in bpy.data.objects[new].data.materials],bounds_unreal_cm=[coords.min(0).tolist(),coords.max(0).tolist()])
 result=dict(result='NEAR_LEAF_FAMILY_VARIANT_SAVED_REOPENED',name=name,pid=os.getpid(),source_sha256=spec['source_sha256'],blend_sha256=sha(dest),before_triangles=len(src['faces']),after_triangles=len(actual['faces']),retained_components=35885,modified_components=sum(len(p['kept'])<p['vertices'] for p in plans),maximum_sampled_surface_error_m=max(p['sampled_surface_error_m'] for p in plans),bounds_exact=True,wood_exact=True,lods=[row],production_accepted=False,seconds=time.perf_counter()-started);write(folder/'manifest.json',result)
 write(folder/'authoring-config.json',dict(source_directory=folder.relative_to(R).as_posix(),blend_name=dest.name,variants=[dict(name=new,replaces=spec['source_object'])],export_material_roles=['ClusterBark','IndividualLeaves','ClusterBranches','LeafClusters']));return result
def recover_author(name):
 owner();folder=H/name;spec=next(r for r in read(H/'family-inputs.json') if r['name']==name)
 failure=read(H/('author-'+name+'-response.json'))['structuredContent'];assert failure['status']=='error' and 'int64 is not JSON serializable' in failure['message']
 assert Path(bpy.data.filepath).resolve()==Path(spec['source']).resolve() and sha(Path(spec['source']))==spec['source_sha256'] and not (folder/'manifest.json').exists()
 payload=folder/'candidate-near.npz';r=dict(result='FAILED_UNSAVED_AUTHORING_INSPECTED',pid=os.getpid(),objects=[o.name for o in bpy.data.objects],dirty=bpy.data.is_dirty,candidate_arrays_sha256=sha(payload),source_unchanged=True)
 assert len([o for o in bpy.data.objects if o.name.startswith('SM_Island02_NearLeaf03')])==1
 payload.rename(folder/'attempt1-candidate-near.npz');write(folder/'attempt1-recovery.json',r);bpy.ops.wm.open_mainfile(filepath=str(spec['source']),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty;return r
def measure(name):
 owner();folder=H/name;manifest=read(folder/'manifest.json');assert Path(bpy.data.filepath).resolve()==(folder/'NearLeafFamily03.blend').resolve() and not bpy.data.is_dirty and sha(folder/'NearLeafFamily03.blend')==manifest['blend_sha256']
 a=dict(np.load(folder/'source-near.npz'));b=dict(np.load(folder/'candidate-near.npz'));current=arrays(bpy.data.objects[manifest['lods'][0]['name']].data);assert all(np.array_equal(b[k],current[k]) for k in b)
 plans=read(folder/'leaf-plan.json')['rows'];rows=[];started=time.perf_counter()
 def data(x,indices):
  xyz=x['vertices_cm'][x['faces'][indices]];ix=np.arange(xyz.shape[0]*3).reshape(-1,3);return xyz,x['corner_normals'][indices],x['corner_uvs'][indices],tree(xyz.reshape(-1,3),ix)
 def direction(a,b):
  xyz,normals,uv,_=a;other,on,ou,bvh=b;distance=0.;angle=0.;uv_error=0.
  for t,ns,tex in zip(xyz,normals,uv):
   for w in WEIGHTS:
    point=w@t;hit=bvh.find_nearest(Vector(point));assert hit;q=np.array(hit[0]);j=hit[2];distance=max(distance,float(hit[3]));v0=other[j,1]-other[j,0];v1=other[j,2]-other[j,0];v2=q-other[j,0];d00=v0@v0;d01=v0@v1;d11=v1@v1;denom=d00*d11-d01*d01;assert abs(denom)>1e-20
    b1=(d11*(v2@v0)-d01*(v2@v1))/denom;b2=(d00*(v2@v1)-d01*(v2@v0))/denom;bary=np.array([1-b1-b2,b1,b2]);n0=w@ns;n1=bary@on[j];n0/=np.linalg.norm(n0);n1/=np.linalg.norm(n1);angle=max(angle,float(np.degrees(np.arccos(np.clip(n0@n1,-1,1)))));uv_error=max(uv_error,float(np.linalg.norm(w@tex-bary@ou[j])))
  return distance,angle,uv_error
 for p in plans:
  if len(p['kept'])==p['vertices']:continue
  before=data(a,p['source_triangles']);after=data(b,p['candidate_triangles']);ab=direction(before,after);ba=direction(after,before);rows.append(dict(component=p['component'],surface_error_m=max(ab[0],ba[0]),normal_angle_deg=max(ab[1],ba[1]),uv_error=max(ab[2],ba[2]),samples=7*(len(before[0])+len(after[0]))))
 assert len(rows)==manifest['modified_components'];summary={k:{str(q):float(np.percentile([r[k] for r in rows],q)) for q in [50,90,99,100]} for k in ['surface_error_m','normal_angle_deg','uv_error']};assert summary['surface_error_m']['100']<=.004001
 result=dict(result='VARIANT_INDEPENDENT_SURFACE_SAMPLES_PASS',name=name,changed_components=len(rows),samples=sum(r['samples'] for r in rows),per_component_maxima_percentiles=summary,seconds=time.perf_counter()-started,scope='Original versus saved candidate, symmetric nearest-point samples per corresponding component; source-space units, not continuous bounds. Per-component maxima, not all-sample percentiles. Native visual acceptance pending.');write(folder/'surface-summary.json',result);write(folder/'surface-measurement.json',dict(result,rows=rows));return result
def export(name):return runpy.run_path(str(R/'scripts/game/export_new_island_crown_prototype.py'))['main'](H/name/'authoring-config.json','export-1')
def close():
 owner();assert not bpy.data.is_dirty;r=dict(result='NEAR_LEAF_FAMILY_SOURCE_CLOSED',pid=os.getpid(),checkpoint=bpy.data.filepath);write(H/'source-closed.json',r)
 from bl_ext.user_default.mcp import mcp_to_blender_server
 mcp_to_blender_server.stop();return r
