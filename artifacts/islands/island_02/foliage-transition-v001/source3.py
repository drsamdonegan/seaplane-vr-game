"""Reuse the duplicated distant-LOD slot; source authoring through Blender MCP."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,os,runpy
H=Path(__file__).parent;R=Path('C:/Users/User/Desktop/seaplane-vr-game');P=H/'guarded-40mm/pilot-A01';W=H/'four-lod/pilot-A01';SOURCE=P/'DriftwoodCove_FoliageTransition02.blend';BASE='eb012b55ca66b6ccf94a9ef3344d40023f470e08213d29b355367adea8f1b6ad';OLD='SM_Island02_Transition02_Crown_A01';NEW='SM_Island02_Transition03_Crown_A01'
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def arrays(mesh):return runpy.run_path(str(R/'scripts/game/export_new_island_crown_prototype.py'))['arrays'](mesh)
def inspect():
 assert sha(SOURCE)==BASE;bpy.ops.wm.open_mainfile(filepath=str(SOURCE),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty
 a=arrays(bpy.data.objects[OLD+'_LOD3'].data);b=arrays(bpy.data.objects[OLD+'_LOD4'].data);assert all(np.array_equal(a[k],b[k]) for k in a)
 W.mkdir(parents=True,exist_ok=False);r=dict(result='IDENTICAL_DISTANT_LOD_CONFIRMED',pid=os.getpid(),parent_source=str(SOURCE),parent_sha256=BASE,identical_fields=list(a),triangles=len(a['faces']),scope='Original distant LOD2 and LOD3 are identical in positions, triangles, materials, normals and UVs. Keep the first at its existing .1 screen threshold; remove the redundant later .025 slot.');(W/'inspection.json').write_text(json.dumps(r,indent=2)+'\n');return r
def author():
 assert Path(bpy.data.filepath).resolve()==SOURCE.resolve() and not bpy.data.is_dirty and sha(SOURCE)==BASE;assert (W/'inspection.json').exists();rows=[];expected=[];dest=W/'DriftwoodCove_FoliageTransition03.blend';assert not dest.exists()
 for image in bpy.data.images:
  if image.source=='FILE':image.filepath=bpy.path.abspath(image.filepath)
 for lod in range(4):
  obj=bpy.data.objects[OLD+(f'_LOD{lod}' if lod else '')];d=arrays(obj.data);name=NEW+(f'_LOD{lod}' if lod else '');obj.name=name;obj.data.name=name;xyz=d['vertices_cm'][np.unique(d['faces'])]*[100,-100,100];rows.append(dict(name=name,lod=lod,replaces='SM_Island02_Twig01_Crown_A01',triangles=len(d['faces']),bounds_unreal_cm=[xyz.min(0).tolist(),xyz.max(0).tolist()],guarded_parent_arrays_exact=True));expected.append(d)
 bpy.data.objects.remove(bpy.data.objects[OLD+'_LOD4'],do_unlink=True)
 for image in bpy.data.images:
  if image.source=='FILE':image.filepath=bpy.path.relpath(image.filepath,start=str(W))
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,check_existing=False,relative_remap=False);bpy.ops.wm.open_mainfile(filepath=str(dest),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty
 for row,old in zip(rows,expected):
  now=arrays(bpy.data.objects[row['name']].data);assert all(np.array_equal(old[k],now[k]) for k in old)
 cfg=dict(source_directory=W.relative_to(R).as_posix(),blend_name=dest.name,variants=[dict(name=NEW,replaces='SM_Island02_Twig01_Crown_A01')],export_material_roles=['ClusterBark','IndividualLeaves','ClusterBranches','LeafClusters']);(W/'authoring-config.json').write_text(json.dumps(cfg,indent=2)+'\n');r=dict(result='FOUR_LOD_PILOT_SAVED_REOPENED',blend_sha256=sha(dest),parent_source=str(SOURCE),parent_source_sha256=BASE,lods=rows,author_sha256=sha(__file__));(W/'manifest.json').write_text(json.dumps(r,indent=2)+'\n');return r
def export():return runpy.run_path(str(R/'scripts/game/export_new_island_crown_prototype.py'))['main'](W/'authoring-config.json','export-1')
def close():
 assert not bpy.data.is_dirty and sha(SOURCE)==BASE
 from bl_ext.user_default.mcp import mcp_to_blender_server
 r=dict(result='FOUR_LOD_SOURCE_CLOSED',pid=os.getpid(),parent_sha256=sha(SOURCE));(W/'closed.json').write_text(json.dumps(r,indent=2)+'\n');mcp_to_blender_server.stop();return r
