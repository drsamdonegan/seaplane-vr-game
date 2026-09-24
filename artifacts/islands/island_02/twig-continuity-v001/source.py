"""Inspect and author source foliage only through official Blender MCP."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,os,runpy
H=Path(__file__).parent;R=Path('C:/Users/User/Desktop/seaplane-vr-game')
SOURCE=H.with_name('crown-lod-v001')/'DriftwoodCove_CrownLOD01.blend'
BASE='70cb1024bca40021aa288dd995951d727f253d9a8c15a03eb317b27814dc0181'
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(name,value):(H/name).write_text(json.dumps(value,indent=2)+'\n')
def inspect():
 assert sha(SOURCE)==BASE;bpy.ops.wm.open_mainfile(filepath=str(SOURCE),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty
 arr=runpy.run_path(str(R/'scripts/game/export_new_island_crown_prototype.py'))['arrays'];rows=[]
 for obj in sorted(bpy.context.scene.objects,key=lambda x:x.name):
  data=arr(obj.data);path=H/(obj.name+'.npz');assert not path.exists();np.savez_compressed(path,**data)
  rows.append(dict(name=obj.name,vertices=len(data['vertices_cm']),polygons=len(obj.data.polygons),triangles=len(data['faces']),materials=[m.name for m in obj.data.materials],roles={str(i):int((data['material_indices']==i).sum()) for i in np.unique(data['material_indices'])},file=str(path),sha256=sha(path),transform=[list(x) for x in obj.matrix_world]))
 r=dict(result='TWIG_SOURCE_INSPECTED',pid=os.getpid(),source=str(SOURCE),source_sha256=BASE,clean=not bpy.data.is_dirty,objects=rows);write('source-inspection.json',r);return r
def close():
 assert not bpy.data.is_dirty and sha(SOURCE)==BASE
 from bl_ext.user_default.mcp import mcp_to_blender_server
 r=dict(result='TWIG_SOURCE_CLOSED',pid=os.getpid(),source_sha256=sha(SOURCE));write('source-closed.json',r);mcp_to_blender_server.stop();return r

def plan():
 from mathutils import Vector
 from mathutils.bvhtree import BVHTree
 assert Path(bpy.data.filepath).resolve()==SOURCE.resolve() and not bpy.data.is_dirty and sha(SOURCE)==BASE
 data=dict(np.load(H/'SM_Island02_CrownLOD01.npz'));v=data['vertices_cm'];f=data['faces'];roles=data['material_indices'];wood=np.flatnonzero(np.isin(roles,[0,2]));leaf=np.flatnonzero(roles==1)
 wb=BVHTree.FromPolygons(v.tolist(),f[wood].tolist(),all_triangles=True);lb=BVHTree.FromPolygons(v.tolist(),f[leaf].tolist(),all_triangles=True)
 detail=json.loads((H/'source-connectivity.json').read_text())[0]['components_detail'];candidates=[c for c in detail if c['roles']=={'2':c['triangles']} and c['wood_gap_m']>.05 and c['leaf_gap_m']>.1]
 labels=np.load(H/'wood-components-lod0.npy')
 chosen=[];removed=[];samples_total=0
 for c in candidates:
  ids=np.flatnonzero(labels==c['component']);assert len(ids)==c['triangles'] and np.all(roles[ids]==2);own=set(np.flatnonzero(np.isin(wood,ids)).tolist());wg=.15;lg=100.;ncount=0
  for tri in v[f[ids]]:
   a,b,z=tri;steps=max(1,int(np.ceil(max(np.linalg.norm(a-b),np.linalg.norm(b-z),np.linalg.norm(z-a))/.008)))
   for i in range(steps+1):
    for j in range(steps-i+1):
     p=Vector(a+(b-a)*i/steps+(z-a)*j/steps);hit=lb.find_nearest(p);lg=min(lg,hit[3]);hits=wb.find_nearest_range(p,.15)
     for hit in hits:
      if hit[2] not in own:wg=min(wg,hit[3])
     ncount+=1
  take=wg>.033 and lg>.083;row=dict(component=c['component'],faces=ids.tolist(),sampled_wood_gap_m=wg,sampled_leaf_gap_m=lg,cover_radius_bound_m=.008,guaranteed_minimum_wood_gap_m=wg-.008,guaranteed_minimum_leaf_gap_m=lg-.008,samples=ncount,remove=take);chosen.append(row);samples_total+=ncount
  if take:removed.extend(ids.tolist())
 np.save(H/'remove-near-triangles.npy',np.asarray(sorted(removed),dtype=np.int32))
 r=dict(result='TWIG_PRUNING_PLAN',source_sha256=BASE,candidates=len(chosen),removed_components=sum(x['remove'] for x in chosen),removed_triangles=len(removed),samples=samples_total,rows=chosen,scope='Only isolated material2 branch components with a conservative sampled surface-distance lower bound; all leaf and trunk geometry protected. No scene/source mutation.');write('pruning-plan.json',r);return {k:v for k,v in r.items() if k!='rows'}

def joined_plan():
 from mathutils import Vector
 from mathutils.bvhtree import BVHTree
 assert Path(bpy.data.filepath).resolve()==SOURCE.resolve() and not bpy.data.is_dirty and sha(SOURCE)==BASE
 d=dict(np.load(H/'SM_Island02_CrownLOD01.npz'));v=d['vertices_cm'];f=d['faces'];roles=d['material_indices'];labels=np.load(H/'wood-components-lod0.npy');wood=np.flatnonzero(np.isin(roles,[0,2]));leaf=np.flatnonzero(roles==1)
 wb=BVHTree.FromPolygons(v.tolist(),f[wood].tolist(),all_triangles=True);lb=BVHTree.FromPolygons(v.tolist(),f[leaf].tolist(),all_triangles=True);parent=list(range(int(labels.max())+1));joins=set();samples_total=0
 def root(i):
  while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
  return i
 def samples(tri,spacing):
  a,b,z=tri;n=max(1,int(np.ceil(max(np.linalg.norm(a-b),np.linalg.norm(b-z),np.linalg.norm(z-a))/spacing)))
  for i in range(n+1):
   for j in range(n-i+1):yield Vector(a+(b-a)*i/n+(z-a)*j/n)
 # Join intersecting/near-touching triangle shells, not just shared vertices.
 for fid in np.flatnonzero(roles==2):
  label=int(labels[fid])
  for point in samples(v[f[fid]],.02):
   for hit in wb.find_nearest_range(point,.022):
    other=int(labels[wood[hit[2]]]);a,b=root(label),root(other)
    if a!=b:parent[b]=a;joins.add(tuple(sorted((label,other))))
   samples_total+=1
 merged=np.array([root(int(x)) if x>=0 else -1 for x in labels]);np.save(H/'wood-joined-components.npy',merged);groups=[];remove=[]
 for label in sorted(set(merged[roles==2])):
  ids=np.flatnonzero(merged==label)
  if np.any(roles[ids]==0):continue
  points=v[f[ids]];minimum_leaf=min(lb.find_nearest(Vector(p))[3] for p in points.reshape(-1,3))
  if minimum_leaf<.083:continue
  own=set(np.flatnonzero(np.isin(wood,ids)).tolist());wg=.15;lg=100.;ncount=0
  for tri in points:
   for point in samples(tri,.008):
    lg=min(lg,lb.find_nearest(point)[3])
    for hit in wb.find_nearest_range(point,.15):
     if hit[2] not in own:wg=min(wg,hit[3])
    ncount+=1
  take=wg>.033 and lg>.083;groups.append(dict(component=int(label),original_components=sorted(set(map(int,labels[ids]))),faces=ids.tolist(),samples=ncount,wood_gap_lower_bound_m=max(0,wg-.008),leaf_gap_lower_bound_m=max(0,lg-.008),remove=take))
  if take:remove.extend(ids.tolist())
 assert remove;np.save(H/'remove-joined-near-triangles.npy',np.asarray(sorted(remove),dtype=np.int32));r=dict(result='TWIG_JOINED_SURFACE_PLAN',source_sha256=BASE,joins=len(joins),join_samples=samples_total,join_radius_m=.022,sampling_cover_m=.008,removed_groups=sum(x['remove'] for x in groups),removed_triangles=len(remove),rows=groups,scope='Touching/intersecting branch shells merged before pruning. Remove only isolated leaf-free twig fragments. All bark and leaf geometry exact.');write('joined-pruning-plan.json',r);return {k:v for k,v in r.items() if k!='rows'}

def variant(name):return next(x for x in json.loads((H/'variants.json').read_text())['variants'] if x['name']==name)
def inspect_variant(name):
 spec=variant(name);source=Path(spec['source']);assert sha(source)==spec['source_sha256'];bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty
 arr=runpy.run_path(str(R/'scripts/game/export_new_island_crown_prototype.py'))['arrays'];rows=[]
 for lod in range(4):
  obj=bpy.data.objects[name+(f'_LOD{lod}' if lod else '')];data=arr(obj.data);export=spec['exports'][lod];path=R/export['arrays'];assert sha(path)==export['arrays_sha256'];old=dict(np.load(path));assert np.array_equal(data['vertices_cm']*100,old['vertices_cm']);assert np.array_equal(data['faces'],old['faces']);assert np.array_equal(data['material_indices'],old['material_indices']);assert np.array_equal(data['corner_uvs'],old['corner_uvs']);assert np.max(np.abs(data['corner_normals']-old['corner_normals']))<.0001
  rows.append(dict(lod=lod,source_triangles=len(data['faces']),export_arrays_sha256=sha(path),materials=[m.name for m in obj.data.materials],position_uv_topology_exact=True))
 out=H/name;out.mkdir(exist_ok=False);r=dict(result='TWIG_VARIANT_INSPECTED',pid=os.getpid(),source=spec['source'],source_sha256=sha(source),rows=rows);(out/'inspection.json').write_text(json.dumps(r,indent=2)+'\n');return r

def author_variant(name):
 spec=variant(name);source=Path(spec['source']);out=H/name;assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty and sha(source)==spec['source_sha256'];assert json.loads((out/'inspection.json').read_text())['result']=='TWIG_VARIANT_INSPECTED';dest=out/'DriftwoodCove_TwigContinuity01.blend';assert not dest.exists()
 arr=runpy.run_path(str(R/'scripts/game/export_new_island_crown_prototype.py'))['arrays'];made=[];rows=[];expected=[]
 for image in bpy.data.images:
  if image.source=='FILE':image.filepath=bpy.path.abspath(image.filepath)
 for lod in range(4):
  original=bpy.data.objects[name+(f'_LOD{lod}' if lod else '')];before=arr(original.data);branch=np.flatnonzero(before['material_indices']==2);remove=branch[np.asarray(spec['remove_branch_ordinals'][lod])];keep=np.ones(len(before['faces']),dtype=bool);keep[remove]=False;new=spec['new_name']+(f'_LOD{lod}' if lod else '');mesh=bpy.data.meshes.new(new);mesh.from_pydata(before['vertices_cm'].tolist(),[],before['faces'][keep].tolist())
  for mat in original.data.materials:mesh.materials.append(mat)
  mesh.polygons.foreach_set('material_index',before['material_indices'][keep]);mesh.polygons.foreach_set('use_smooth',np.ones(len(mesh.polygons),dtype=bool));mesh.uv_layers.new(name='UVMap').data.foreach_set('uv',before['corner_uvs'][keep].ravel());mesh.attributes.new('custom_normal','FLOAT_VECTOR','CORNER').data.foreach_set('vector',before['corner_normals'][keep].ravel());mesh.update();obj=bpy.data.objects.new(new,mesh);bpy.context.collection.objects.link(obj);obj.hide_render=bool(lod);obj['lod']=lod;obj['island_feature']='island_02';obj['source_prototype']=name;made.append(obj)
  after=arr(mesh);assert np.array_equal(before['vertices_cm'],after['vertices_cm'])
  for key in ('faces','material_indices','corner_uvs'):assert np.array_equal(before[key][keep],after[key]),key
  assert np.max(np.abs(before['corner_normals'][keep]-after['corner_normals']))<1e-6;expected.append(after);coords=after['vertices_cm'][np.unique(after['faces'])]*[100,-100,100]
  rows.append(dict(name=new,replaces=name,lod=lod,triangles=len(after['faces']),removed_triangles=len(remove),materials=[m.name for m in mesh.materials],bounds_unreal_cm=[coords.min(0).tolist(),coords.max(0).tolist()],retained_geometry_uv_roles_exact=True,maximum_normal_delta=float(np.max(np.abs(before['corner_normals'][keep]-after['corner_normals'])))))
 for obj in list(bpy.data.objects):
  if obj not in made:bpy.data.objects.remove(obj,do_unlink=True)
 for image in bpy.data.images:
  if image.source=='FILE':image.filepath=bpy.path.relpath(image.filepath,start=str(out))
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,check_existing=False,relative_remap=False);bpy.ops.wm.open_mainfile(filepath=str(dest),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty
 for row,old in zip(rows,expected):
  now=arr(bpy.data.objects[row['name']].data)
  assert all(np.array_equal(old[key],now[key]) for key in old)
 cfg=dict(source_directory=out.relative_to(R).as_posix(),blend_name=dest.name,variants=[dict(name=spec['new_name'],replaces=name)],export_material_roles=['ClusterBark','IndividualLeaves','ClusterBranches','LeafClusters']);(out/'authoring-config.json').write_text(json.dumps(cfg,indent=2)+'\n');result=dict(result='TWIG_VARIANT_SAVED_REOPENED',blend_sha256=sha(dest),parent_source=spec['source'],parent_source_sha256=sha(source),plan_sha256=sha(H/'joined-pruning-plan.json'),author_sha256=sha(__file__),lods=rows);(out/'manifest.json').write_text(json.dumps(result,indent=2)+'\n');return result

def export_variant(name):return runpy.run_path(str(R/'scripts/game/export_new_island_crown_prototype.py'))['main'](H/name/'authoring-config.json','export-1')
