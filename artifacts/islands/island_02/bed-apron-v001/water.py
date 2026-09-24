from pathlib import Path
import json
H=Path(__file__).parent;DEST='/Game/SeaplaneVR/Islands/Island02/BedApron_V1Trial'
def prepare(N,s,out):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');proof=json.loads((H/'baseline.json').read_text())['saved'];atlas=json.loads((H/'atlas-manifest.json').read_text());path=H/'T_EntranceApron01_Bathymetry.png';assert N.sha(path)==atlas['image_sha256']
 old_path='/Game/SeaplaneVR/Islands/Island02/ShorelineForm_V1Trial/T_ShorelineForm01_Bathymetry.T_ShorelineForm01_Bathymetry';old=U.load_asset(old_path);assert not U.EditorAssetLibrary.does_asset_exist(DEST+'/T_EntranceApron01_Bathymetry')
 task=U.AssetImportTask();task.filename=str(path);task.destination_path=DEST;task.destination_name='T_EntranceApron01_Bathymetry';task.automated=True;task.save=False;task.factory=U.TextureFactory();U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);assert len(task.imported_object_paths)==1;tex=U.load_asset(task.imported_object_paths[0])
 for k in ('srgb','compression_settings','address_x','address_y','filter','mip_gen_settings','lod_group'):tex.set_editor_property(k,old.get_editor_property(k))
 tex.set_virtual_texture_streaming(old.get_editor_property('virtual_texture_streaming'));U.SystemLibrary.execute_console_command(U.get_editor_subsystem(U.UnrealEditorSubsystem).get_editor_world(),'Editor.AsyncTextureCompilationFinishAll');assert U.EditorAssetLibrary.save_loaded_asset(tex,False)
 rows={}
 for label,parent_path,mi_path in [('Original',proof['parent'],proof['material']),('Optics06','/Game/SeaplaneVR/Islands/Island02/WaterExit_V2Trial/M_Exit_AtlasOptics06','/Game/SeaplaneVR/Islands/Island02/WaterExit_V2Trial/MI_Exit_AtlasOptics06')]:
  assert not U.EditorAssetLibrary.does_asset_exist(DEST+'/M_Apron_'+label);parent=U.load_asset(parent_path);mat=U.EditorAssetLibrary.duplicate_asset(parent.get_path_name(),DEST+'/M_Apron_'+label);nodes=[n for n in E.get_material_expressions(mat) if isinstance(n,U.MaterialExpressionTextureSample) and n.get_editor_property('texture')==old];assert len(nodes)==1;nodes[0].set_editor_property('texture',tex)
  before_sig,sig,before,after=N.module('new_island_water_coast_native').exact_graph(N,parent,mat,dict(old_texture=old_path,texture=tex.get_path_name()));errors=list(E.recompile_material(mat));assert not errors;assert U.EditorAssetLibrary.save_loaded_asset(mat,False);mi=U.EditorAssetLibrary.duplicate_asset(mi_path,DEST+'/MI_Apron_'+label);E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False);rows[label]=dict(material=mi.get_path_name(),parent=mat.get_path_name(),signature=sig,compile_errors=errors,graph=after)
 N.write(H/'water-manifest.json',dict(texture=tex.get_path_name(),candidates=rows));return dict(result='APRON_WATER_CANDIDATES_SAVED_UNASSIGNED',candidates={k:v['material'] for k,v in rows.items()})

def refine(N,s,out,label='Grazing07',limits='.12,.30'):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');record=json.loads((H/'water-manifest.json').read_text());old=record['candidates']['Optics06'];assert label not in record['candidates'];path=DEST+'/M_Apron_'+label;assert not U.EditorAssetLibrary.does_asset_exist(path)
 mat=U.EditorAssetLibrary.duplicate_asset(old['parent'],path);changes={}
 for i,angle in [('3','abs(normalize(Eye-P).z)'),('22','Raw.x/max(Raw.y,1)'),('24','D.x/max(D.y,1)')]:
  node=U.find_object(None,mat.get_path_name()+':MaterialExpressionCustom_'+i);code=node.get_editor_property('code');needle='float coverage=max(inside,passage);';assert code.count(needle)==1;new=code.replace(needle,'float coverage=max(inside,passage)*(1-smoothstep('+limits+','+angle+'));');node.set_editor_property('code',new);changes[i]=new
 errors=list(E.recompile_material(mat));assert not errors;sig,graph=W.graph_proof(N,mat);expected=json.loads(json.dumps(old['graph']).replace(old['parent'],mat.get_path_name()))
 for node in expected['nodes']:
  i=node['node'].split(':')[-1].removeprefix('MaterialExpressionCustom_')
  if i in changes:node['properties']['code']=changes[i]
 V.C.equal(graph,expected,'Only three declared grazing-fade expressions differ');assert U.EditorAssetLibrary.save_loaded_asset(mat,False);mi=U.EditorAssetLibrary.duplicate_asset(old['material'],DEST+'/MI_Apron_'+label);E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False);record['candidates'][label]=dict(material=mi.get_path_name(),parent=mat.get_path_name(),signature=sig,compile_errors=errors,graph=graph,scope='Only correction coverage fades over cosine '+limits+' in Custom3/22/24; no texture or graph connection changes.');N.write(H/'water-manifest.json',record);return dict(result='APRON_'+label.upper()+'_SAVED_UNASSIGNED',material=mi.get_path_name(),signature=sig)
