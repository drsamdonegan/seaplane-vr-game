"""Measured distant-branch prototype, through official Blender MCP only."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,os,runpy
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
SRC=H.with_name('twig-continuity-v001')/'SM_Island02_CrownLOD01/DriftwoodCove_TwigContinuity01.blend'
SOURCE_SHA='d106234537ce74c03e0a7222f735b1e0ed1031f4954e016f38529c3cd5aac53f'
SOURCE_OBJ='SM_Island02_Twig01_CrownLOD01_LOD2'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def write(p,x):Path(p).write_text(json.dumps(x,indent=2)+'\n')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def arrays(mesh):return runpy.run_path(str(R/'scripts/game/export_new_island_crown_prototype.py'))['arrays'](mesh)
def owner():assert os.getpid()==read(R/'gates/mcp/aaa190-distant-branches-source-1/blender-mcp-process.json')['pid']
def inspect():
 owner();assert not bpy.data.is_dirty and sha(SRC)==SOURCE_SHA;bpy.ops.wm.open_mainfile(filepath=str(SRC),use_scripts=False,load_ui=False)
 obj=bpy.data.objects[SOURCE_OBJ];a=arrays(obj.data);exp=read(SRC.parent/'export-1/manifest.json')['rows'][2];assert sha(R/exp['arrays'])==exp['arrays_sha256'];b=dict(np.load(R/exp['arrays']))
 assert np.array_equal(a['vertices_cm']*100,b['vertices_cm'])
 for k in ['faces','material_indices','corner_uvs']:assert np.array_equal(a[k],b[k]),k
 assert np.max(abs(a['corner_normals']-b['corner_normals']))<.0001 and len(a['faces'])==8116
 np.savez_compressed(H/'original-far.npz',**a)
 branch=np.where(a['material_indices']==2)[0];faces=a['faces'][branch];parent=np.arange(len(a['vertices_cm']))
 def root(i):
  while parent[i]!=i:parent[i]=parent[parent[i]];i=int(parent[i])
  return i
 for face in faces:
  for i in face[1:]:parent[root(int(i))]=root(int(face[0]))
 groups={}
 for index,face in zip(branch,faces):groups.setdefault(root(int(face[0])),[]).append(int(index))
 components=[]
 for key,indices in groups.items():
  verts=np.unique(a['faces'][indices]);xyz=a['vertices_cm'][verts];components.append(dict(id=int(key),triangles=len(indices),vertices=len(verts),extent_m=(xyz.max(0)-xyz.min(0)).tolist(),face_indices=indices))
 write(H/'branch-components.json',components)
 result=dict(result='DISTANT_BRANCH_SOURCE_INSPECTED',pid=os.getpid(),source=str(SRC),source_sha256=SOURCE_SHA,source_object=SOURCE_OBJ,vertices=len(a['vertices_cm']),triangles=len(a['faces']),material_triangle_counts={str(i):int(np.sum(a['material_indices']==i)) for i in np.unique(a['material_indices'])},branch_components=len(components),component_triangle_counts=sorted([r['triangles'] for r in components]),modifiers=[m.type for m in obj.modifiers],transforms=dict(location=list(obj.location),scale=list(obj.scale),rotation=list(obj.rotation_euler)));write(H/'inspection.json',result);return result

def author():
 owner();assert Path(bpy.data.filepath).resolve()==SRC.resolve() and not bpy.data.is_dirty and sha(SRC)==SOURCE_SHA
 obj=bpy.data.objects[SOURCE_OBJ];a=arrays(obj.data);saved=dict(np.load(H/'original-far.npz'));assert all(np.array_equal(a[k],saved[k]) for k in a)
 cfg=read(H/'simplification-config.json');limit=cfg['surface_error_limit_m'];assert limit==.003
 options=read(H/'branch-face-options.json');eligible=[r for r in options if r['max_surface_error_m']<=limit];assert len(eligible)==1080
 removed=set(fi for r in eligible for fi in r['source_faces']);retained=[i for i in range(len(a['faces'])) if i not in removed]
 faces=a['faces'][retained].tolist();normals=list(a['corner_normals'][retained]);uvs=list(a['corner_uvs'][retained]);roles=a['material_indices'][retained].tolist();plans=[]
 for row in eligible:
  fi=row['retained_face'];tri=a['faces'][fi];back_ids=[i for i in row['source_faces'] if i!=fi];back_uv=[];back_norm=[]
  # Copy the corresponding corners from the original opposite faces. Do not
  # negate smooth radial normals (especially the axial tip) or invent new UVs.
  for vertex in tri[::-1]:
   point=a['vertices_cm'][vertex];choices=[]
   for oi in back_ids:
    xyz=a['vertices_cm'][a['faces'][oi]];area=float(np.linalg.norm(np.cross(xyz[1]-xyz[0],xyz[2]-xyz[0])))
    for j in range(3):
     if np.array_equal(xyz[j],point):choices.append((area,oi,j))
   assert choices;_,oi,j=max(choices);back_uv.append(a['corner_uvs'][oi,j]);back_norm.append(a['corner_normals'][oi,j])
  start=len(faces);faces.extend([tri.tolist(),tri[::-1].tolist()]);normals.extend([a['corner_normals'][fi],np.array(back_norm)]);uvs.extend([a['corner_uvs'][fi],np.array(back_uv)]);roles.extend([2,2]);plans.append(dict(row,candidate_faces=[start,start+1]))
 name='SM_Island02_DistantBranches01_LOD1';mesh=bpy.data.meshes.new(name);mesh.from_pydata(a['vertices_cm'].tolist(),[],faces)
 for mat in obj.data.materials:mesh.materials.append(mat)
 mesh.polygons.foreach_set('material_index',roles);mesh.polygons.foreach_set('use_smooth',np.ones(len(faces),bool));mesh.uv_layers.new(name='UVMap').data.foreach_set('uv',np.concatenate(uvs).ravel());mesh.attributes.new('custom_normal','FLOAT_VECTOR','CORNER').data.foreach_set('vector',np.concatenate(normals).ravel());mesh.update();candidate=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(candidate);actual=arrays(mesh)
 for k in ['faces','corner_uvs']:assert np.array_equal(actual[k][:len(retained)],a[k][retained]),k
 assert np.max(abs(actual['corner_normals'][:len(retained)]-a['corner_normals'][retained]))<1e-6
 xyz=a['vertices_cm'][np.unique(a['faces'])];newxyz=actual['vertices_cm'][np.unique(actual['faces'])];assert np.array_equal(xyz.min(0),newxyz.min(0)) and np.array_equal(xyz.max(0),newxyz.max(0));assert len(actual['faces'])==7036
 np.savez_compressed(H/'candidate-far.npz',**actual);write(H/'branch-plan.json',dict(retained_source_faces=retained,modified=plans))
 for o in list(bpy.data.objects):
  if o not in [obj,candidate]:bpy.data.objects.remove(o,do_unlink=True)
 obj.hide_render=True;candidate.hide_render=False
 for image in bpy.data.images:
  if image.source=='FILE':image.filepath=bpy.path.abspath(image.filepath)
 dest=H/'DistantBranches01.blend';assert not dest.exists();bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,check_existing=False,relative_remap=False);bpy.ops.wm.open_mainfile(filepath=str(dest),use_scripts=False,load_ui=False);check=arrays(bpy.data.objects[name].data);assert all(np.array_equal(actual[k],check[k]) for k in actual);assert sha(SRC)==SOURCE_SHA
 coords=newxyz*[100,-100,100];row=dict(name=name,replaces=SOURCE_OBJ,lod=1,triangles=len(actual['faces']),materials=[m.name for m in bpy.data.objects[name].data.materials],bounds_unreal_cm=[coords.min(0).tolist(),coords.max(0).tolist()])
 result=dict(result='DISTANT_BRANCH_SOURCE_SAVED_REOPENED',pid=os.getpid(),blend_sha256=sha(dest),source_sha256=SOURCE_SHA,before_triangles=8116,after_triangles=7036,modified_components=len(plans),all_branch_components_retained=1125,leaves_and_trunk_exact=True,bounds_exact=True,maximum_surface_error_m=max(p['max_surface_error_m'] for p in plans),lods=[row],production_accepted=False)
 write(H/'manifest.json',result);write(H/'authoring-config.json',dict(source_directory=H.relative_to(R).as_posix(),blend_name=dest.name,variants=[dict(name=name,replaces=SOURCE_OBJ)],export_material_roles=['ClusterBark','IndividualLeaves','ClusterBranches','LeafClusters']));return result

def measure():
 owner();manifest=read(H/'manifest.json');assert Path(bpy.data.filepath).resolve()==(H/'DistantBranches01.blend').resolve() and not bpy.data.is_dirty
 from mathutils import Vector
 from mathutils.bvhtree import BVHTree
 a=dict(np.load(H/'original-far.npz'));b=arrays(bpy.data.objects[manifest['lods'][0]['name']].data);saved=dict(np.load(H/'candidate-far.npz'));assert all(np.array_equal(b[k],saved[k]) for k in b);plan=read(H/'branch-plan.json');rows=[]
 for p in plan['modified']:
  original=a['vertices_cm'][a['faces'][p['source_faces']]];candidate=b['vertices_cm'][b['faces'][p['candidate_faces']]];assert np.array_equal(candidate[0],a['vertices_cm'][a['faces'][p['retained_face']]]) and np.array_equal(candidate[1],candidate[0][::-1])
  tree=BVHTree.FromPolygons(candidate[0].tolist(),[(0,1,2)],all_triangles=True);maximum=max(float(tree.find_nearest(Vector(v))[3]) for v in original.reshape(-1,3));assert maximum<=.003001
  rows.append(dict(component=p['component'],maximum_original_vertex_distance_m=maximum))
 for slot in [0,3]:
  ia=np.where(a['material_indices']==slot)[0];ib=np.where(b['material_indices']==slot)[0]
  for k in ['faces','corner_uvs','corner_normals']:assert np.array_equal(a[k][ia],b[k][ib]),(slot,k)
 result=dict(result='SAVED_DISTANT_BRANCH_POSITIONAL_BOUND_VERIFIED',source_sha256=sha(SRC),blend_sha256=sha(H/'DistantBranches01.blend'),components=len(rows),maximum_surface_error_m=max(r['maximum_original_vertex_distance_m'] for r in rows),leaves_and_trunk_exact=True,proof='Independent Blender BVH vertex-to-triangle distance bounds full original surface by convexity. Candidate is an original face, reverse coincident face adds no surface distance. Geometry only; interpolated UV/normals and shadow appearance can differ. Runtime wind and moving native views still require verification.');write(H/'surface-measurement.json',dict(result,rows=rows));write(H/'surface-summary.json',result);return result

def export():return runpy.run_path(str(R/'scripts/game/export_new_island_crown_prototype.py'))['main'](H/'authoring-config.json','export-1')

def close():
 owner();assert not bpy.data.is_dirty;r=dict(result='DISTANT_BRANCH_SOURCE_CLOSED',pid=os.getpid(),checkpoint=bpy.data.filepath);write(H/'source-closed.json',r)
 from bl_ext.user_default.mcp import mcp_to_blender_server
 mcp_to_blender_server.stop();return r
