"""Import matched low-complexity concept meshes, save, and read render geometry."""
import json,array
from pathlib import Path
DEST='/Game/SeaplaneVR/Islands/Island02/ArchBedFairing_V1Trial'
def run(N,s,H):
 U=N.U;assert s['selected']=='Original'
 exp=json.loads((H/'export-manifest.json').read_text())
 assert N.sha(Path(exp['source']))==exp['source_sha256']
 present=set(U.EditorAssetLibrary.list_assets(DEST,True,False))
 expected={DEST+'/'+n+'.'+n for n in exp['meshes'][0]['materials']+[exp['meshes'][0]['mesh']]}
 partial={DEST+'/'+n+'.'+n for n in exp['meshes'][0]['materials']+['SM_ArchCorner_Control02']}
 assert present in (set(),expected,partial),'Only a fresh destination or the inspected partial first import may be used'
 if present==partial:
  obj=U.load_asset(DEST+'/SM_ArchCorner_Control02')
  assert list(obj.get_editor_property('asset_import_data').extract_filenames())==[exp['meshes'][0]['fbx'].replace('\\','/')]
  assert U.EditorAssetLibrary.rename_asset(obj.get_path_name(),DEST+'/'+exp['meshes'][0]['mesh'])
 c=U.find_object(None,s['targets']['cliff']);old=c.static_mesh
 sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);rows=[]
 for e in exp['meshes']:
  assert N.sha(Path(e['fbx']))==e['sha256']
  I=N.module('import_s21');I.FBX=e['fbx'];I.DEST=DEST
  if not U.EditorAssetLibrary.does_asset_exist(DEST+'/'+e['mesh']):
   original_set=I.set_property
   def set_named(obj,key,value,applied):return original_set(obj,key,True if key=='use_source_name_for_asset' else value,applied)
   I.set_property=set_named
   override,pipeline=I.get_fbx_pipeline();N.write(H/(e['mesh']+'-pipeline.json'),pipeline);I.import_fbx(override)
  mesh=U.load_asset(DEST+'/'+e['mesh']);assert isinstance(mesh,U.StaticMesh)
  slots=list(mesh.get_editor_property('static_materials'))
  assert [str(m.material_slot_name) for m in slots]==e['materials'][:4],'Crop has no beach-contact triangles; only unused fifth slot may be absent'
  tail=old.get_editor_property('static_materials')[4];assert str(tail.material_slot_name)==e['materials'][4]
  mesh.set_editor_property('static_materials',slots+[tail])
  sub.set_lod_build_settings(mesh,0,sub.get_lod_build_settings(old,0))
  for k in ('collision_trace_flag','double_sided_geometry'):mesh.get_editor_property('body_setup').set_editor_property(k,old.get_editor_property('body_setup').get_editor_property(k))
  for i in range(5):mesh.set_material(i,old.get_material(i))
  U.EditorAssetLibrary.set_metadata_tag(mesh,'SeaplaneVR.SourceFbxSha256',e['sha256'])
  assert U.EditorAssetLibrary.save_loaded_asset(mesh,False)
  assert mesh.get_num_triangles(0)==e['triangles']
  sections=[]
  for j in range(mesh.get_num_sections(0)):
   values=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,0,j);files={}
   for label,typ,items in [('positions','f',(v for p in values[0] for v in (p.x,p.y,p.z))),('indices','I',values[1])]:
    path=H/(e['mesh']+f'-section{j}-{label}.bin');payload=array.array(typ,items)
    with path.open('wb') as stream:payload.tofile(stream)
    files[label]=dict(path=str(path),sha256=N.sha(path),bytes=path.stat().st_size)
   sections.append(dict(section=j,triangles=len(values[1])//3,files=files))
  rows.append(dict(asset=mesh.get_path_name(),triangles=mesh.get_num_triangles(0),sections=sections))
 for asset in U.EditorAssetLibrary.list_assets(DEST,True,False):
  obj=U.load_asset(asset);assert U.EditorAssetLibrary.save_loaded_asset(obj,False)
 r=dict(result='COARSE_PAIR_IMPORTED_SAVED_UNASSIGNED',meshes=rows,scope='Cropped geometric concept only; not production topology, collision or material fidelity acceptance.')
 N.write(H/'native-import.json',r);return r
