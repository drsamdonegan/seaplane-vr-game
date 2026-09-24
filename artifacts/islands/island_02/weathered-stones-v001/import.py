"""Import four stones and prove triangulated source positions before saving."""
from pathlib import Path
import json,math,collections
def run(N,H,DEST):
 U=N.U;I=N.module('import_navigation_runtime');I.common.DEST=DEST;I.common.enable_interchange_fbx();manifest=json.loads((H/'export-manifest.json').read_text());source=json.loads((H/'source-manifest.json').read_text());assert N.sha(Path(source['source']))==source['sha256']==manifest['source_sha256'];proof=[];material=U.load_asset('/Game/SeaplaneVR/Islands/Island02/ReefShelf_V1Trial/M_ReefStone01');assert material
 for row in manifest['meshes']:
  path=DEST+'/'+row['mesh'];assert not U.EditorAssetLibrary.does_asset_exist(path);assert N.sha(Path(row['fbx']))==row['fbx_sha256'];expected=json.loads((H/(row['mesh']+'-expected.json')).read_text());assert N.sha(H/(row['mesh']+'-expected.json'))==row['expected_sha256']
  override,settings=I.pipeline(row['fbx'])
  partial=DEST+'/ReefFracture_0_001'
  if row['variant']=='0' and U.EditorAssetLibrary.does_asset_exist(partial):
   assert len(U.EditorAssetLibrary.list_assets(DEST,True,False))==1
   mesh=U.load_asset(partial);settings['recovered_verified_partial']=partial
  else:
   task=U.AssetImportTask();task.filename=row['fbx'];task.destination_path=DEST;task.automated=True;task.save=False;task.options=override;U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);U.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False);assert len(task.imported_object_paths)==1;mesh=U.load_asset(task.imported_object_paths[0])
  assert mesh.get_num_sections(0)==1 and mesh.get_num_triangles(0)==row['triangles']
  data=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,0,0);vertices=[N.xyz(v) for v in data[0]];indices=list(data[1]);nearest=[];error=0
  for v in vertices:
   distances=[sum((a-b)**2 for a,b in zip(v,p)) for p in expected['vertices_cm']];best=min(range(len(distances)),key=distances.__getitem__);error=max(error,math.sqrt(distances[best]));nearest.append(best)
  assert error<.001,error
  actual=collections.Counter(tuple(sorted(nearest[j] for j in indices[i:i+3])) for i in range(0,len(indices),3));wanted=collections.Counter(tuple(sorted(t)) for t in expected['triangles']);assert actual==wanted,'Triangulated native surface differs from source'
  expected_normals={vi:expected['corner_normals'][index] for index,vi in enumerate(v for face in expected['triangles'] for v in face)}
  normal_error=0
  for index,normal in enumerate(data[2]):
   a=N.xyz(normal);b=expected_normals[nearest[index]];dot=sum(x*y for x,y in zip(a,b))/max(1e-12,math.sqrt(sum(x*x for x in a)*sum(y*y for y in b)));normal_error=max(normal_error,math.degrees(math.acos(max(-1,min(1,dot)))))
  assert normal_error<.5,normal_error
  imported_path=mesh.get_path_name()
  if mesh.get_name()!=row['mesh']:
   assert not U.EditorAssetLibrary.find_package_referencers_for_asset(imported_path,True)
   assert U.EditorAssetLibrary.rename_asset(imported_path,path)
   mesh=U.load_asset(path)
  assert mesh.get_name()==row['mesh']
  mesh.set_material(0,material);S=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);S.enable_section_collision(mesh,False,0,0);U.EditorAssetLibrary.set_metadata_tag(mesh,'SeaplaneVR.SourceFbxSha256',row['fbx_sha256']);assert U.EditorAssetLibrary.save_loaded_asset(mesh,False);proof.append(dict(variant=row['variant'],mesh=mesh.get_path_name(),triangles=mesh.get_num_triangles(0),maximum_vertex_error_cm=error,maximum_normal_error_degrees=normal_error,source_topology_exact=True,settings=settings,fbx_sha256=row['fbx_sha256']))
 N.clean_world();r=dict(result='REEF_CLUSTER_IMPORT_FIDELITY_VERIFIED',meshes=proof,source_sha256=source['sha256']);N.write(H/'import-proof.json',r);return r
