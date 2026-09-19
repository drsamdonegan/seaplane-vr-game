"""Intermediate foliage LOD pilot; run exclusively through official Blender MCP."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,os,runpy
H=Path(__file__).parent;WORK=H/'guarded-40mm';R=Path('C:/Users/User/Desktop/seaplane-vr-game');T=H.with_name('twig-continuity-v001')/'SM_Island02_Crown_A01';NAME='SM_Island02_Twig01_Crown_A01'
SOURCE=T/'DriftwoodCove_TwigContinuity01.blend';BASE='bd9522a68071fb1dfaacc2fd91f4420a85219fce14c1e6905b06f94d305d0475'
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(name,value):(WORK/name).write_text(json.dumps(value,indent=2)+'\n')
def arrays(mesh):return runpy.run_path(str(R/'scripts/game/export_new_island_crown_prototype.py'))['arrays'](mesh)
def inspect():
 assert sha(SOURCE)==BASE;bpy.ops.wm.open_mainfile(filepath=str(SOURCE),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty
 rows=[]
 for obj in bpy.context.scene.objects:
  data=arrays(obj.data);rows.append(dict(name=obj.name,triangles=len(data['faces']),polygons=len(obj.data.polygons),materials=[m.name for m in obj.data.materials],transform=[list(x) for x in obj.matrix_world]))
 r=dict(result='FOLIAGE_TRANSITION_SOURCE_INSPECTED',pid=os.getpid(),source=str(SOURCE),sha256=BASE,clean=not bpy.data.is_dirty,objects=rows,images=[dict(name=x.name,path=bpy.path.abspath(x.filepath)) for x in bpy.data.images if x.source=='FILE']);write('source-inspection.json',r);return r

def simplify():
 """Collapse short leaf boundary edges only; never remove a leaf component."""
 from collections import defaultdict,Counter
 assert Path(bpy.data.filepath).resolve()==SOURCE.resolve() and not bpy.data.is_dirty and sha(SOURCE)==BASE
 before=arrays(bpy.data.objects[NAME].data);leaf_ids=np.flatnonzero(before['material_indices']==1);points=before['vertices_cm'][before['faces'][leaf_ids]]
 unique,first,inv=np.unique(points.reshape(-1,3),axis=0,return_index=True,return_inverse=True);faces=inv.reshape(-1,3);parent=np.arange(len(unique))
 def root(i):
  while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
  return int(i)
 for face in faces:
  a=root(face[0])
  for b in face[1:]:parent[root(b)]=a
 groups=defaultdict(list)
 for i,f in enumerate(faces):groups[root(f[0])].append(i)
 uv_all=before['corner_uvs'][leaf_ids].reshape(-1,2);n_all=before['corner_normals'][leaf_ids].reshape(-1,3);uv=uv_all[first];normal=n_all[first]
 uv_spread=float(np.max(np.abs(uv_all-uv[inv])));n_spread=float(np.max(np.abs(n_all-normal[inv])));assert uv_spread<1e-6 and n_spread<1e-5,(uv_spread,n_spread)
 cfg=json.loads((H/'simplification-config.json').read_text());mapping=np.arange(len(unique));maximum_distance=cfg['maximum_vertex_displacement_m'];maximum_uv=cfg['maximum_uv_displacement'];minimum_cos=np.cos(np.radians(cfg['maximum_normal_degrees']));minimum_faces=cfg['minimum_triangles_per_reduced_leaf'];collapsed=0;preserved=[];max_error=0.;changed_components=0
 for ids in groups.values():
  f=faces[ids].copy();original=f.copy();survivors=np.arange(len(f));verts=np.unique(f);members={int(i):[int(i)] for i in verts};changed=False
  while len(f)>minimum_faces:
   counts=Counter(tuple(sorted((int(a),int(b)))) for tri in f for a,b in ((tri[0],tri[1]),(tri[1],tri[2]),(tri[2],tri[0])))
   edges=sorted((float(np.linalg.norm(unique[a]-unique[b])),a,b) for (a,b),count in counts.items() if count==1)
   accepted=False
   for distance,a,b in edges:
    if distance>maximum_distance:break
    for src,dst in ((a,b),(b,a)):
     moved=members[src]+members[dst];delta=np.linalg.norm(unique[moved]-unique[dst],axis=1)
     if delta.max()>maximum_distance or np.linalg.norm(uv[moved]-uv[dst],axis=1).max()>maximum_uv or (normal[moved]@normal[dst]).min()<minimum_cos:continue
     trial=f.copy();trial[trial==src]=dst;keep=(trial[:,0]!=trial[:,1])&(trial[:,1]!=trial[:,2])&(trial[:,2]!=trial[:,0]);tf=trial[keep]
     if len(tf)!=len(f)-1 or len(tf)<minimum_faces:continue
     old=unique[original[survivors[keep]]];new=unique[tf];on=np.cross(old[:,1]-old[:,0],old[:,2]-old[:,0]);nn=np.cross(new[:,1]-new[:,0],new[:,2]-new[:,0])
     if np.any(np.linalg.norm(nn,axis=1)<1e-10) or np.any((on*nn).sum(1)<=0):continue
     ua=uv[original[survivors[keep]]];ub=uv[tf];a=ua[:,1]-ua[:,0];b=ua[:,2]-ua[:,0];va=a[:,0]*b[:,1]-a[:,1]*b[:,0];a=ub[:,1]-ub[:,0];b=ub[:,2]-ub[:,0];vb=a[:,0]*b[:,1]-a[:,1]*b[:,0]
     if np.any(va*vb<=0):continue
     f=tf;survivors=survivors[keep];members[dst]=moved;del members[src];mapping[moved]=dst;max_error=max(max_error,float(delta.max()));collapsed+=1;changed=True;accepted=True;break
    if accepted:break
   if not accepted:break
  assert len(f)>0 and len(np.unique(f))>=3
  preserved.append(len(f));changed_components+=int(changed)
 mapped=mapping[faces];keep=(mapped[:,0]!=mapped[:,1])&(mapped[:,1]!=mapped[:,2])&(mapped[:,2]!=mapped[:,0]);assert len(faces)-int(keep.sum())==collapsed
 wood=np.flatnonzero(before['material_indices']!=1);woodp=before['vertices_cm'][before['faces'][wood]]
 p=np.concatenate([woodp,unique[mapped[keep]]]);u=np.concatenate([before['corner_uvs'][wood],uv[mapped[keep]]]);n=np.concatenate([before['corner_normals'][wood],normal[mapped[keep]]]);roles=np.concatenate([before['material_indices'][wood],np.ones(int(keep.sum()),dtype=np.int32)])
 data=dict(vertices_cm=p.reshape(-1,3),faces=np.arange(p.size//3,dtype=np.int32).reshape(-1,3),material_indices=roles,corner_normals=n,corner_uvs=u)
 np.savez_compressed(WORK/'intermediate-source-arrays.npz',**data);np.savez_compressed(WORK/'collapse-plan.npz',first=first,inv=inv,mapping=mapping,keep=keep,wood=wood,leaf_ids=leaf_ids)
 result=dict(result='LEAF_BOUNDARY_COLLAPSE_PILOT',source_sha256=BASE,components=len(groups),components_changed=changed_components,components_retained=len(preserved),original_triangles=len(before['faces']),intermediate_triangles=len(data['faces']),removed_triangles=collapsed,maximum_source_vertex_displacement_m=max_error,limits=dict(vertex_m=maximum_distance,uv_distance=maximum_uv,normal_degrees=cfg['maximum_normal_degrees']),original_triangle_geometry_and_uv_orientation_guard=True,wood_position_uv_normal_exact=True,uv_vertex_spread=uv_spread,normal_vertex_spread=n_spread,scope='One A01 prototype. All leaves retained; only short boundary edges collapse onto existing same-leaf vertices. Intermediate source only; original near and three far models unchanged.');write('simplification.json',result);return result

def simplify2():
 prior=H/'conservative-20mm';prior.mkdir(exist_ok=False)
 for name in ('simplification.json','intermediate-source-arrays.npz','collapse-plan.npz'):(prior/name).write_bytes((H/name).read_bytes())
 return simplify()

def author():
 assert Path(bpy.data.filepath).resolve()==SOURCE.resolve() and not bpy.data.is_dirty and sha(SOURCE)==BASE
 out=WORK/'pilot-A01';out.mkdir(exist_ok=False);dest=out/'DriftwoodCove_FoliageTransition02.blend';new_name='SM_Island02_Transition02_Crown_A01';mid=dict(np.load(WORK/'intermediate-source-arrays.npz'));materials=list(bpy.data.objects[NAME].data.materials);made=[];rows=[];expected=[]
 for image in bpy.data.images:
  if image.source=='FILE':image.filepath=bpy.path.abspath(image.filepath)
 for lod,original_lod in enumerate((0,None,1,2,3)):
  name=new_name+(f'_LOD{lod}' if lod else '')
  if original_lod is not None:
   original=bpy.data.objects[NAME+(f'_LOD{original_lod}' if original_lod else '')];obj=original.copy();obj.data=original.data.copy();obj.name=name;obj.data.name=name;bpy.context.collection.objects.link(obj);data=arrays(obj.data);assert all(np.array_equal(data[k],v) for k,v in arrays(original.data).items())
  else:
   mesh=bpy.data.meshes.new(name);mesh.from_pydata(mid['vertices_cm'].tolist(),[],mid['faces'].tolist())
   for mat in materials:mesh.materials.append(mat)
   mesh.polygons.foreach_set('material_index',mid['material_indices']);mesh.polygons.foreach_set('use_smooth',np.ones(len(mesh.polygons),dtype=bool));mesh.uv_layers.new(name='UVMap').data.foreach_set('uv',mid['corner_uvs'].ravel());mesh.attributes.new('custom_normal','FLOAT_VECTOR','CORNER').data.foreach_set('vector',mid['corner_normals'].ravel());mesh.update();obj=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(obj);data=arrays(mesh)
   for k in ('vertices_cm','faces','material_indices','corner_uvs'):assert np.array_equal(data[k],mid[k]),k
   assert np.max(np.abs(data['corner_normals']-mid['corner_normals']))<1e-6
  obj.hide_render=bool(lod);obj['lod']=lod;obj['island_feature']='island_02';obj['source_prototype']=NAME;made.append(obj);expected.append(data);xyz=data['vertices_cm'][np.unique(data['faces'])]*[100,-100,100];rows.append(dict(name=name,lod=lod,replaces=NAME,triangles=len(data['faces']),bounds_unreal_cm=[xyz.min(0).tolist(),xyz.max(0).tolist()],original_lod=original_lod,original_exact=original_lod is not None))
 for obj in list(bpy.data.objects):
  if obj not in made:bpy.data.objects.remove(obj,do_unlink=True)
 for image in bpy.data.images:
  if image.source=='FILE':image.filepath=bpy.path.relpath(image.filepath,start=str(out))
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,check_existing=False,relative_remap=False);bpy.ops.wm.open_mainfile(filepath=str(dest),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty
 for row,old in zip(rows,expected):
  now=arrays(bpy.data.objects[row['name']].data);assert all(np.array_equal(old[k],now[k]) for k in old)
 cfg=dict(source_directory=out.relative_to(R).as_posix(),blend_name=dest.name,variants=[dict(name=new_name,replaces=NAME)],export_material_roles=['ClusterBark','IndividualLeaves','ClusterBranches','LeafClusters']);(out/'authoring-config.json').write_text(json.dumps(cfg,indent=2)+'\n');result=dict(result='FOLIAGE_TRANSITION_SAVED_REOPENED',blend_sha256=sha(dest),parent_source=str(SOURCE),parent_source_sha256=BASE,lods=rows,author_sha256=sha(__file__),simplification=json.loads((WORK/'simplification.json').read_text()));(out/'manifest.json').write_text(json.dumps(result,indent=2)+'\n');return result
def export():return runpy.run_path(str(R/'scripts/game/export_new_island_crown_prototype.py'))['main'](WORK/'pilot-A01/authoring-config.json','export-1')
def close():
 assert not bpy.data.is_dirty and sha(SOURCE)==BASE
 from bl_ext.user_default.mcp import mcp_to_blender_server
 r=dict(result='FOLIAGE_TRANSITION_SOURCE_CLOSED',pid=os.getpid(),source_sha256=sha(SOURCE));write('source-closed.json',r);mcp_to_blender_server.stop();return r
