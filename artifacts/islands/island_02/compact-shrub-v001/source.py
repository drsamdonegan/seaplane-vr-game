"""AAA107 compact shrub geometry, executed only through official Blender MCP."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,os,runpy
H=Path(__file__).parent;R=Path('C:/Users/User/Desktop/seaplane-vr-game')
P=H.with_name('shrub-detail-review-v001');SOURCE=P/'ShrubSprays01.blend';TARGET=H/'CompactShrubs01.blend'
arr=runpy.run_path(str(R/'scripts/game/export_new_island_crown_prototype.py'))['arrays']
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(n,v):(H/n).write_text(json.dumps(v,indent=2)+'\n')
def inspect():
 assert not bpy.data.is_dirty and not TARGET.exists()
 assert sha(SOURCE)==read(P/'manifest.json')['blend_sha256']
 bpy.ops.wm.open_mainfile(filepath=str(SOURCE),use_scripts=False,load_ui=False)
 rows=[]
 for row in read(P/'manifest.json')['lods']:
  d=arr(bpy.data.objects[row['name']].data);pts=d['vertices_cm'][d['faces']]
  rows.append(dict(name=row['name'],lod=row['lod'],triangles=len(d['faces']),bounds=[pts.min((0,1)).tolist(),pts.max((0,1)).tolist()]))
 v=dict(result='COMPACT_PARENT_INSPECTED',pid=os.getpid(),parent_sha256=sha(SOURCE),rows=rows);write('source-inspection.json',v);return v
def height(z):
 return np.where(z<=.18,z,np.where(z<=1.5,.18+.14*(z-.18),.3648+.60*(z-1.5)))
def slope(z):return np.where(z<=.18,1.,np.where(z<=1.5,.14,.60))
def author():
 assert read(H/'source-inspection.json')['pid']==os.getpid() and not bpy.data.is_dirty and not TARGET.exists()
 assert Path(bpy.data.filepath).resolve()==SOURCE.resolve();expected={};rows=[];deps=[]
 for im in bpy.data.images:
  if im.source=='FILE':
   im.filepath=bpy.path.abspath(im.filepath);assert Path(im.filepath).exists();deps.append(dict(path=im.filepath,sha256=sha(im.filepath)))
 for row in read(P/'manifest.json')['lods']:
  obj=bpy.data.objects[row['name']];d=arr(obj.data);coords=d['vertices_cm'][d['faces']].copy();before=coords.copy();normals=d['corner_normals'].copy();wood=d['material_indices']!=2
  coords[wood,:,2]=height(before[wood,:,2]);normals[wood,:,2]/=slope(before[wood,:,2]);normals[wood]/=np.linalg.norm(normals[wood],axis=2,keepdims=True)
  groups=[];prior=None
  for i in np.flatnonzero(~wood):
   anchor=tuple(before[i,0])+tuple(d['corner_uvs'][i,0])
   if anchor!=prior:groups.append([])
   groups[-1].append(int(i));prior=anchor
  assert all(len(g) in (2,3,4) for g in groups)
  max_leaf_shape_error=0.
  for g in groups:
   center=before[g].reshape(-1,3).mean(0);delta=float(height(center[2])-center[2]);coords[g,:,2]+=delta
   max_leaf_shape_error=max(max_leaf_shape_error,float(np.max(np.abs((coords[g]-coords[g][0,0])-(before[g]-before[g][0,0])))))
  assert max_leaf_shape_error<1e-6
  roots=(before[:,:,2]<=.18)&wood[:,None];assert np.array_equal(coords[roots],before[roots])
  name=row['name'].replace('ShrubSprays01','CompactShrubs01');mesh=bpy.data.meshes.new(name)
  mesh.from_pydata(coords.reshape(-1,3).tolist(),[],np.arange(coords.size//3).reshape(-1,3).tolist())
  for m in obj.data.materials:mesh.materials.append(m)
  mesh.polygons.foreach_set('material_index',d['material_indices']);mesh.polygons.foreach_set('use_smooth',np.ones(len(coords),dtype=bool));mesh.uv_layers.new(name='UVMap').data.foreach_set('uv',d['corner_uvs'].ravel());mesh.attributes.new('custom_normal','FLOAT_VECTOR','CORNER').data.foreach_set('vector',normals.ravel());mesh.update();obj.data=mesh;obj.name=name;obj['source_stage']='AAA107'
  a=arr(mesh);assert np.array_equal(a['vertices_cm'][a['faces']],coords);assert np.array_equal(a['corner_uvs'],d['corner_uvs']);assert np.array_equal(a['material_indices'],d['material_indices']);assert np.max(np.abs(a['corner_normals']-normals))<1e-6;expected[name]=a
  pts=coords.reshape(-1,3)*[100,-100,100];r=dict(row,name=name,triangles=len(coords),bounds_unreal_cm=[pts.min(0).tolist(),pts.max(0).tolist()],leaf_cards=len(groups),leaf_shape_max_error_m=max_leaf_shape_error,root_below_018m_exact=True);rows.append(r)
 for im in bpy.data.images:
  if im.source=='FILE':im.filepath=bpy.path.relpath(im.filepath,start=str(H))
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(TARGET),compress=True,check_existing=False,relative_remap=False);bpy.ops.wm.open_mainfile(filepath=str(TARGET),use_scripts=False,load_ui=False)
 for name,d in expected.items():
  a=arr(bpy.data.objects[name].data);assert all(np.array_equal(a[k],d[k]) for k in d)
 assert not bpy.data.is_dirty and sha(SOURCE)==read(P/'manifest.json')['blend_sha256']
 for dep in deps:assert sha(dep['path'])==dep['sha256']
 cfg=dict(source_directory=H.relative_to(R).as_posix(),blend_name=TARGET.name,variants=[dict(name='SM_Island02_CompactShrubs01_'+str(i).zfill(2),replaces='SM_Veg_small_tree_'+str(i).zfill(2)) for i in range(3)],export_material_roles=['ClusterBark','ClusterBranches','LeafClusters']);write('authoring-config.json',cfg)
 v=dict(result='COMPACT_SHRUBS_SAVED_REOPENED',pid=os.getpid(),blend_sha256=sha(TARGET),parent_sha256=sha(SOURCE),author_sha256=sha(__file__),dependencies=deps,lods=rows,scope='All four LODs compacted; fine leaf shapes and UVs preserved, roots below18cm unchanged. Preview candidate only; not native/contact/performance accepted.');write('manifest.json',v);return dict(result=v['result'],blend_sha256=v['blend_sha256'],heights_m=[r['bounds_unreal_cm'][1][2]/100 for r in rows if r['lod']==0])
def export():return runpy.run_path(str(R/'scripts/game/export_new_island_crown_prototype.py'))['main'](H/'authoring-config.json','export-1')
def close():
 assert not bpy.data.is_dirty and sha(TARGET)==read(H/'manifest.json')['blend_sha256']
 from bl_ext.user_default.mcp import mcp_to_blender_server
 v=dict(result='COMPACT_SOURCE_CLOSED',pid=os.getpid());write('source-closed.json',v);mcp_to_blender_server.stop();return v

def recover():
 assert not TARGET.exists()
 bpy.ops.wm.open_mainfile(filepath=str(SOURCE),use_scripts=False,load_ui=False)
 return dict(result="UNSAVED_PARTIAL_SOURCE_RESTORED",dirty=bpy.data.is_dirty)
def author_retry():return author()
