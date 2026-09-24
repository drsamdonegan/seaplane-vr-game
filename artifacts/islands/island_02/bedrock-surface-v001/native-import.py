"""Import the inspected study pair; preserve each occupied material's semantic name."""
import json,array
DEST='/Game/SeaplaneVR/Islands/Island02/BedrockSurface_V1Trial'
ROCK='/Game/SeaplaneVR/Islands/Island02/ShoreIntegration_V1Trial/M_ReefStone01_StoneDepth01.M_ReefStone01_StoneDepth01'
def run(N,s,H):
 U=N.U;assert s['selected']=='Original';exp=json.loads((H/'export-manifest.json').read_text());assert N.sha(__import__('pathlib').Path(exp['source']))==exp['source_sha256'];assert not U.EditorAssetLibrary.list_assets(DEST,True,False),'Fresh study destination required'
 c=U.find_object(None,s['targets']['cliff']);old=c.static_mesh;oldnames=[str(x.material_slot_name) for x in old.get_editor_property('static_materials')];materialmap={name:c.get_material(i) for i,name in enumerate(oldnames)};materialmap['Island02_bedrock']=U.load_asset(ROCK);assert materialmap['Island02_bedrock'];sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);rows=[]
 for e in exp['meshes']:
  assert N.sha(__import__('pathlib').Path(e['fbx']))==e['sha256'];I=N.module('import_s21');I.FBX=e['fbx'];I.DEST=DEST;original=I.set_property
  def set_named(obj,key,value,applied):return original(obj,key,True if key=='use_source_name_for_asset' else False if key=='remove_degenerates' else value,applied)
  I.set_property=set_named;override,pipeline=I.get_fbx_pipeline();N.write(H/(e['mesh']+'-pipeline.json'),pipeline);I.import_fbx(override)
  mesh=U.load_asset(DEST+'/'+e['mesh']);assert isinstance(mesh,U.StaticMesh);slots=[str(x.material_slot_name) for x in mesh.get_editor_property('static_materials')];assert set(slots)<=set(e['materials']) and len(slots)==mesh.get_num_sections(0)
  for i,name in enumerate(slots):assert name in materialmap;mesh.set_material(i,materialmap[name])
  settings=sub.get_lod_build_settings(old,0);settings.set_editor_property('remove_degenerates',False);sub.set_lod_build_settings(mesh,0,settings)
  for k in ('collision_trace_flag','double_sided_geometry'):mesh.get_editor_property('body_setup').set_editor_property(k,old.get_editor_property('body_setup').get_editor_property(k))
  U.EditorAssetLibrary.set_metadata_tag(mesh,'SeaplaneVR.SourceFbxSha256',e['sha256']);assert U.EditorAssetLibrary.save_loaded_asset(mesh,False)
  sections=[]
  for j in range(mesh.get_num_sections(0)):
   values=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,0,j);files={}
   for label,typ,items in [('positions','f',(v for p in values[0] for v in (p.x,p.y,p.z))),('indices','I',values[1])]:
    path=H/(e['mesh']+f'-section{j}-{label}.bin');payload=array.array(typ,items)
    with path.open('wb') as stream:payload.tofile(stream)
    files[label]=dict(path=str(path),sha256=N.sha(path),bytes=path.stat().st_size)
   sections.append(dict(section=j,source_material_index=e['materials'].index(slots[j]),slot=slots[j],triangles=len(values[1])//3,files=files))
  rows.append(dict(asset=mesh.get_path_name(),triangles=mesh.get_num_triangles(0),expected_triangles=e['triangles'],sections=sections))
 for path in U.EditorAssetLibrary.list_assets(DEST,True,False):assert U.EditorAssetLibrary.save_loaded_asset(U.load_asset(path),False)
 r=dict(result='CONNECTED_STUDY_IMPORTED_SAVED_UNASSIGNED',meshes=rows,rock_material=ROCK,scope='Read buffer proof and inspect images before accepting any art; production is unchanged.');N.write(H/'native-import.json',r);return r
