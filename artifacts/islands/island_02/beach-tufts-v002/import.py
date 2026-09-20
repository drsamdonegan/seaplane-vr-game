"""Five saved unassigned derivatives; preserve shared source grass and its textures."""
from pathlib import Path
import json
def run(N,H,DEST):
 U=N.U;I=N.module('import_navigation_runtime');I.common.DEST=DEST;I.common.enable_interchange_fbx();manifest=json.loads((H/'export-manifest.json').read_text());source=json.loads((H/'source-manifest.json').read_text());assert N.sha(Path(source['source']))==source['sha256']==manifest['source_sha256'];S=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);groups={g['variant']:g for g in json.loads((H/'groups.json').read_text())};rows=[]
 for variant in 'ABCDE':
  files=[x for x in manifest['meshes'] if x['variant']==variant];files.sort(key=lambda x:x['lod']);assert len(files)==4;name=files[0]['name'];path=DEST+'/'+name;assert not U.EditorAssetLibrary.does_asset_exist(path)
  for x in files:assert N.sha(Path(x['fbx']))==x['fbx_sha256']
  override,settings=I.pipeline(files[0]['fbx']);task=U.AssetImportTask();task.filename=files[0]['fbx'];task.destination_path=DEST;task.automated=True;task.save=False;task.options=override;U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);U.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False);assert len(task.imported_object_paths)==1;mesh=U.load_asset(task.imported_object_paths[0])
  if mesh.get_name()!=name:assert U.EditorAssetLibrary.rename_asset(mesh.get_path_name(),path);mesh=U.load_asset(path)
  for f in files[1:]:assert S.import_lod(mesh,f['lod'],f['fbx'])==f['lod']
  mesh.set_material(0,U.load_asset(groups[variant]['material']))
  for lod in range(4):
   S.enable_section_collision(mesh,False,lod,0);build=S.get_lod_build_settings(mesh,lod);build.set_editor_property('use_full_precision_u_vs',True);build.set_editor_property('recompute_normals',False);build.set_editor_property('recompute_tangents',False);S.set_lod_build_settings(mesh,lod,build)
  assert S.set_lod_screen_sizes(mesh,groups[variant]['screens']);assert [mesh.get_num_triangles(i) for i in range(4)]==[3*x for x in groups[variant]['triangles']];assert I.common.collision_facts(mesh)['simple_count']==0;U.EditorAssetLibrary.set_metadata_tag(mesh,'SeaplaneVR.BeachTuftSourceSha256',source['sha256']);assert U.EditorAssetLibrary.save_loaded_asset(mesh,False);rows.append(dict(variant=variant,mesh=mesh.get_path_name(),triangles=[mesh.get_num_triangles(i) for i in range(4)],screens=list(S.get_lod_screen_sizes(mesh)),material=mesh.get_material(0).get_path_name()))
 r=dict(result='BEACH_TUFTS_IMPORTED_SAVED_UNASSIGNED',meshes=rows);N.write(H/'import-proof.json',r);read_buffers(N,H,DEST);N.clean_world();return r
def read_buffers(N,H,DEST):
 U=N.U;S=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);rows=[]
 for variant in 'ABCDE':
  m=U.load_asset(DEST+'/SM_BeachTuft02_'+variant);assert m and m.get_num_lods()==4
  for lod in range(4):
   assert m.get_num_sections(lod)==1 and not S.is_section_collision_enabled(m,lod,0);d=U.ProceduralMeshLibrary.get_section_from_static_mesh(m,lod,0);rows.append(dict(variant=variant,lod=lod,positions=[N.xyz(v) for v in d[0]],indices=list(d[1]),normals=[N.xyz(v) for v in d[2]],uvs=[[v.x,v.y] for v in d[3]]))
 N.write(H/'native-buffers.json',rows);return dict(result='BEACH_TUFTS_NATIVE_BUFFERS_READ',lods=len(rows))
