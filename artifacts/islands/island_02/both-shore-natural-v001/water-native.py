from pathlib import Path
import json
H=Path(__file__).parent;DEST='/Game/SeaplaneVR/Islands/Island02/ShoreNatural_V1'
OLD_TEX='/Game/SeaplaneVR/Islands/Island02/ShoreGradeWater_V1Trial/T_ShoreGrade01_Bathymetry.T_ShoreGrade01_Bathymetry'
def main(N,s,world):
 U=N.U;E=U.MaterialEditingLibrary;row=next(r for r in s['rows'] if r['label']=='GEN_Sea');source=U.load_asset(row['facts']['materials'][0]);parent=source.get_editor_property('parent');old=U.load_asset(OLD_TEX);proof=json.loads((H/'atlas-manifest.json').read_text());path=H/'T_ShoreNatural01_Bathymetry.png';assert N.sha(path)==proof['image_sha256'];names=['T_ShoreNatural01_Bathymetry','M_ShoreNatural01_Water','MI_ShoreNatural01_Water'];assert not any(U.EditorAssetLibrary.does_asset_exist(DEST+'/'+name) for name in names)
 inspected=N.module('new_island_water_native').graph_proof(N,parent)[0];expected=json.loads((H/'materials.json').read_text())[source.get_path_name()];assert inspected==expected['signature']
 task=U.AssetImportTask();task.filename=str(path);task.destination_path=DEST;task.destination_name=names[0];task.automated=True;task.save=False;task.replace_existing=False;task.factory=U.TextureFactory();U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);assert len(task.imported_object_paths)==1;tex=U.load_asset(task.imported_object_paths[0])
 for key in ('srgb','compression_settings','address_x','address_y','filter','mip_gen_settings','lod_group'):tex.set_editor_property(key,old.get_editor_property(key))
 tex.set_virtual_texture_streaming(old.get_editor_property('virtual_texture_streaming'));U.SystemLibrary.execute_console_command(world,'Editor.AsyncTextureCompilationFinishAll');assert [tex.blueprint_get_size_x(),tex.blueprint_get_size_y()]==[proof['size']]*2
 mat=U.EditorAssetLibrary.duplicate_asset(parent.get_path_name(),DEST+'/'+names[1]);assert mat;nodes=[n for n in E.get_material_expressions(mat) if isinstance(n,(U.MaterialExpressionTextureSample,U.MaterialExpressionTextureObject)) and n.get_editor_property('texture')==old];assert len(nodes)==2
 for n in nodes:n.set_editor_property('texture',tex)
 before_sig,signature,before,after=N.module('new_island_water_coast_native').exact_graph(N,parent,mat,dict(old_texture=OLD_TEX,texture=tex.get_path_name()));assert before_sig==inspected
 def bindings(m):return {n.get_name():n.get_editor_property('texture').get_path_name() for n in E.get_material_expressions(m) if isinstance(n,(U.MaterialExpressionTextureObject,U.MaterialExpressionTextureSample)) and n.get_editor_property('texture')}
 assert bindings(mat)=={k:(tex.get_path_name() if v==OLD_TEX else v) for k,v in bindings(parent).items()};errors=E.recompile_material(mat);assert errors is not None and not list(errors),str(errors)
 mi=U.EditorAssetLibrary.duplicate_asset(source.get_path_name(),DEST+'/'+names[2]);assert mi;E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);Q=N.module('probe_production_water')
 for kind in ['scalar','vector','texture']:
  get=getattr(E,'get_material_instance_'+kind+'_parameter_value');assert {str(n):Q.encode(get(mi,n)) for n in getattr(E,'get_'+kind+'_parameter_names')(mi)}==expected['parameters'][kind]
 packages={}
 for obj in [tex,mat,mi]:
  assert U.EditorAssetLibrary.save_loaded_asset(obj,False);p='unreal/SeaplaneVR/Content/'+obj.get_path_name()[6:].split('.')[0]+'.uasset';packages[p]=N.sha(N.ROOT/p)
 s['water_candidate']=mi.get_path_name();r=dict(result='OPTICAL_ATLAS_UPDATED_WITH_IDENTICAL_WATER_GRAPH',material=s['water_candidate'],packages=packages,graph_signature=signature,compile_errors=list(errors),only_texture_changed=True);N.write(H/'water-import.json',r);return r
