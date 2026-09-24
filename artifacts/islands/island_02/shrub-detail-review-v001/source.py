"""Intermediate shrub foliage, authored solely through official Blender MCP."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,os,runpy
H=Path(__file__).parent;R=Path('C:/Users/User/Desktop/seaplane-vr-game');P=H.with_name('small-plants-v001');SOURCE=P/'DriftwoodCove_SmallPlants.blend';BASE='0a169d7e709a46fc6284cc23f1038221ab45dec4a37c2dd7cf72d8326ea5dd46'
arr=runpy.run_path(str(R/'scripts/game/export_new_island_crown_prototype.py'))['arrays']
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(name,v):(H/name).write_text(json.dumps(v,indent=2)+'\n')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def cards(d):
 ids=np.flatnonzero(d['material_indices']==2);groups=[];prior=None
 for i in ids:
  anchor=tuple(d['vertices_cm'][d['faces'][i,0]])+tuple(d['corner_uvs'][i,0])
  if anchor!=prior:groups.append([])
  groups[-1].append(int(i));prior=anchor
 assert len(groups)==7311,(len(groups),len(ids))
 assert sum(map(len,groups))==len(ids) and all(len(g) in (2,3) for g in groups)
 return groups
def inspect():
 assert sha(SOURCE)==BASE;bpy.ops.wm.open_mainfile(filepath=str(SOURCE),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty
 out=H/'original-arrays';out.mkdir(exist_ok=False);rows=[]
 for row in read(P/'manifest.json')['lods']:
  obj=bpy.data.objects[row['name']];d=arr(obj.data);assert len(d['faces'])==row['triangles'];p=out/(obj.name+'.npz');np.savez_compressed(p,**d)
  r=dict(name=obj.name,lod=row['lod'],triangles=len(d['faces']),materials=[m.name for m in obj.data.materials],sha256=sha(p),matrix=[list(x) for x in obj.matrix_world],roles={str(i):int((d['material_indices']==i).sum()) for i in np.unique(d['material_indices'])})
  if row['lod']==1:r['cards']=len(cards(d));r['sprigs']=len(cards(d))//3
  rows.append(r)
 result=dict(result='SHRUB_SOURCE_INSPECTED',pid=os.getpid(),source_sha256=BASE,rows=rows);write('source-inspection.json',result);return result

def author():
 assert sha(SOURCE)==BASE and Path(bpy.data.filepath).resolve()==SOURCE.resolve() and not bpy.data.is_dirty
 assert read(H/'source-inspection.json')['result']=='SHRUB_SOURCE_INSPECTED'
 dest=H/'ShrubSprays01.blend';assert not dest.exists();rows=[];expected={};dependencies=[]
 for image in bpy.data.images:
  if image.source=='FILE':
   image.filepath=bpy.path.abspath(image.filepath);path=Path(image.filepath);assert path.exists();dependencies.append(dict(path=str(path),sha256=sha(path)))
 for row in read(P/'manifest.json')['lods']:
  obj=bpy.data.objects[row['name']];old=arr(obj.data);newname=row['name'].replace('SmallPlant','ShrubSprays01');new=dict(row,name=newname);lod=row['lod']
  if lod==2:
   near=arr(bpy.data.objects[row['name'].replace('_LOD2','_LOD1').replace('SmallPlant','ShrubSprays01')].data);groups=cards(near)
   chosen=[i for s in range(2437) for i in groups[3*s+s%3]];wood=np.flatnonzero(old['material_indices']!=2)
   coords=np.concatenate([old['vertices_cm'][old['faces'][wood]],near['vertices_cm'][near['faces'][chosen]]]);uv=np.concatenate([old['corner_uvs'][wood],near['corner_uvs'][chosen]]);normals=np.concatenate([old['corner_normals'][wood],near['corner_normals'][chosen]]);roles=np.concatenate([old['material_indices'][wood],near['material_indices'][chosen]])
   mesh=bpy.data.meshes.new(newname);mesh.from_pydata(coords.reshape(-1,3).tolist(),[],np.arange(coords.size//3).reshape(-1,3).tolist())
   for mat in obj.data.materials:mesh.materials.append(mat)
   mesh.polygons.foreach_set('material_index',roles);mesh.polygons.foreach_set('use_smooth',np.ones(len(roles),dtype=bool));mesh.uv_layers.new(name='UVMap').data.foreach_set('uv',uv.ravel());mesh.attributes.new('custom_normal','FLOAT_VECTOR','CORNER').data.foreach_set('vector',normals.ravel());mesh.update();obj.data=mesh
   after=arr(mesh);assert np.array_equal(after['vertices_cm'][after['faces']],coords);assert np.array_equal(after['corner_uvs'],uv);assert np.array_equal(after['material_indices'],roles);assert np.max(np.abs(after['corner_normals']-normals))<1e-6
   assert np.array_equal(coords[:len(wood)],old['vertices_cm'][old['faces'][wood]])
   new.update(selected_sprig_cards=2437,selected_leaf_triangles=len(chosen),wood_triangles=len(wood),wood_positions_uv_roles_exact=True,maximum_normal_error=float(np.max(np.abs(after['corner_normals']-normals))))
  else:
   after=arr(obj.data);assert all(np.array_equal(after[k],old[k]) for k in old);new['all_arrays_exact']=True
  obj.name=newname;obj['source_stage']='AAA104';obj['source_parent']=row['name'];points=after['vertices_cm'][np.unique(after['faces'])]*[100,-100,100]
  allowed=np.array(row['allowed_bounds_cm']);assert np.all(points.min(0)>=allowed[0]-.001) and np.all(points.max(0)<=allowed[1]+.001)
  new.update(triangles=len(after['faces']),bounds_unreal_cm=[points.min(0).tolist(),points.max(0).tolist()]);rows.append(new);expected[newname]=after
 for image in bpy.data.images:
  if image.source=='FILE':image.filepath=bpy.path.relpath(image.filepath,start=str(H))
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,check_existing=False,relative_remap=False);bpy.ops.wm.open_mainfile(filepath=str(dest),use_scripts=False,load_ui=False)
 assert not bpy.data.is_dirty and sha(SOURCE)==BASE
 for name,before in expected.items():
  after=arr(bpy.data.objects[name].data);assert all(np.array_equal(before[k],after[k]) for k in before)
 for dep in dependencies:assert sha(dep['path'])==dep['sha256']
 cfg=dict(source_directory=H.relative_to(R).as_posix(),blend_name=dest.name,variants=[dict(name='SM_Island02_ShrubSprays01_'+str(i).zfill(2),replaces='SM_Veg_small_tree_'+str(i).zfill(2)) for i in range(3)],export_material_roles=['ClusterBark','ClusterBranches','LeafClusters']);write('authoring-config.json',cfg)
 result=dict(result='SHRUB_INTERMEDIATE_SAVED_REOPENED',pid=os.getpid(),blend_sha256=sha(dest),parent_sha256=BASE,author_sha256=sha(__file__),dependencies=dependencies,lods=rows,scope='Only LOD2 foliage replaced by one original small card per sprig; original LOD2 wood and LOD0/1/3 exact. Candidate not native reviewed.');write('manifest.json',result);return dict(result=result['result'],blend_sha256=result['blend_sha256'],triangles=[x['triangles'] for x in rows])

def export():return runpy.run_path(str(R/'scripts/game/export_new_island_crown_prototype.py'))['main'](H/'authoring-config.json','export-1')
def close():
 assert not bpy.data.is_dirty and sha(SOURCE)==BASE and sha(H/'ShrubSprays01.blend')==read(H/'manifest.json')['blend_sha256']
 from bl_ext.user_default.mcp import mcp_to_blender_server
 r=dict(result='SHRUB_SOURCE_CLOSED',pid=os.getpid());write('source-closed.json',r);mcp_to_blender_server.stop();return r
