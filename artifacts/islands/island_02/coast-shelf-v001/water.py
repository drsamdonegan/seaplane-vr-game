from pathlib import Path
import json
H=Path(__file__).parent;DEST='/Game/SeaplaneVR/Islands/Island02/CoastShelf_V1Trial'
def prepare(N,s,out):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');proof=json.loads((H/'baseline.json').read_text())['saved'];atlas=json.loads((H/'atlas-manifest.json').read_text());path=H/'T_CoastShelf01_Bathymetry.png';assert N.sha(path)==atlas['image_sha256']
 old_path='/Game/SeaplaneVR/Islands/Island02/BedApron_V1Trial/T_EntranceApron01_Bathymetry.T_EntranceApron01_Bathymetry';old=U.load_asset(old_path);assert not U.EditorAssetLibrary.does_asset_exist(DEST+'/T_CoastShelf01_Bathymetry')
 task=U.AssetImportTask();task.filename=str(path);task.destination_path=DEST;task.destination_name='T_CoastShelf01_Bathymetry';task.automated=True;task.save=False;task.factory=U.TextureFactory();U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);assert len(task.imported_object_paths)==1;tex=U.load_asset(task.imported_object_paths[0])
 for k in ('srgb','compression_settings','address_x','address_y','filter','mip_gen_settings','lod_group'):tex.set_editor_property(k,old.get_editor_property(k))
 tex.set_virtual_texture_streaming(old.get_editor_property('virtual_texture_streaming'));U.SystemLibrary.execute_console_command(U.get_editor_subsystem(U.UnrealEditorSubsystem).get_editor_world(),'Editor.AsyncTextureCompilationFinishAll');assert U.EditorAssetLibrary.save_loaded_asset(tex,False)
 rows={}
 for label,parent_path,mi_path in [('Shelf01',proof['parent'],proof['material'])]:
  assert not U.EditorAssetLibrary.does_asset_exist(DEST+'/M_Coast_'+label);parent=U.load_asset(parent_path);mat=U.EditorAssetLibrary.duplicate_asset(parent.get_path_name(),DEST+'/M_Coast_'+label);nodes=[n for n in E.get_material_expressions(mat) if isinstance(n,U.MaterialExpressionTextureSample) and n.get_editor_property('texture')==old];assert len(nodes)==1;nodes[0].set_editor_property('texture',tex)
  before_sig,sig,before,after=N.module('new_island_water_coast_native').exact_graph(N,parent,mat,dict(old_texture=old_path,texture=tex.get_path_name()));errors=list(E.recompile_material(mat));assert not errors;assert U.EditorAssetLibrary.save_loaded_asset(mat,False);mi=U.EditorAssetLibrary.duplicate_asset(mi_path,DEST+'/MI_Coast_'+label);E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False);rows[label]=dict(material=mi.get_path_name(),parent=mat.get_path_name(),signature=sig,compile_errors=errors,graph=after)
 N.write(H/'water-manifest.json',dict(texture=tex.get_path_name(),candidates=rows));return dict(result='COAST_WATER_CANDIDATE_SAVED_UNASSIGNED',candidates={k:v['material'] for k,v in rows.items()})

def refine(N,s,out):
 U=N.U;E=U.MaterialEditingLibrary;V=N.module('make_navigation_scene');W=N.module('new_island_water_native');record=json.loads((H/'water-manifest.json').read_text());old=record['candidates']['Shelf01'];label='RayCoast02';assert label not in record['candidates']
 mat=U.EditorAssetLibrary.duplicate_asset(old['parent'],DEST+'/M_Coast_'+label);changes={}
 coverage='float2 local=UV*50000+float2(-25000,-8000);float inside=1-smoothstep(.85,1.1,length((local-float2(0,16116))/float2(9000,8500)));float passage=(1-smoothstep(1200,2800,abs(local.x)))*smoothstep(-2000,1000,local.y)*(1-smoothstep(11000,14000,local.y));float coverage=max(inside,passage);'
 node=U.find_object(None,mat.get_path_name()+':MaterialExpressionCustom_19');code=node.get_editor_property('code');needle='smoothstep(0,0.02,edge)';assert code.count(needle)==1;new=coverage+code.replace(needle,needle+'*coverage');node.set_editor_property('code',new);changes['19']=new
 node=U.find_object(None,mat.get_path_name()+':MaterialExpressionCustom_22');code=node.get_editor_property('code');needle='float depth=lerp(Raw.x,max(Bed*Bed*5000,0),mask);';assert code.count(needle)==1;new=code.replace(needle,'float depth=lerp(Raw.x,max(Bed*Bed*5000,0),mask*coverage);');node.set_editor_property('code',new);changes['22']=new
 errors=list(E.recompile_material(mat));assert not errors;sig,graph=W.graph_proof(N,mat);expected=json.loads(json.dumps(old['graph']).replace(old['parent'],mat.get_path_name()))
 for node in expected['nodes']:
  i=node['node'].split(':')[-1].removeprefix('MaterialExpressionCustom_')
  if i in changes:node['properties']['code']=changes[i]
 V.C.equal(graph,expected,'Only two coast optical-depth corrections differ');assert U.EditorAssetLibrary.save_loaded_asset(mat,False);mi=U.EditorAssetLibrary.duplicate_asset(old['material'],DEST+'/MI_Coast_'+label);E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False)
 record['candidates'][label]=dict(material=mi.get_path_name(),parent=mat.get_path_name(),signature=sig,compile_errors=errors,graph=graph,scope='Existing lagoon/passage atlas correction retained; outer coast uses actual scene ray depth for consistent absorption. Two Custom nodes only.');N.write(H/'water-manifest.json',record);return dict(result='COAST_RAY_TRIAL_PREPARED',material=mi.get_path_name())

def clamp_deep(N,s,out):
 U=N.U;E=U.MaterialEditingLibrary;V=N.module('make_navigation_scene');W=N.module('new_island_water_native');record=json.loads((H/'water-manifest.json').read_text());old=record['candidates']['RayCoast02'];label='DeepClamp03';assert label not in record['candidates']
 mat=U.EditorAssetLibrary.duplicate_asset(old['parent'],DEST+'/M_Coast_'+label);node=U.find_object(None,mat.get_path_name()+':MaterialExpressionCustom_3');code=node.get_editor_property('code');needle='return lerp(raw,float2(depth,depth/cosine),';assert code.count(needle)==1
 new=code.replace(needle,'raw=lerp(raw,min(raw,float2(4500,4500/cosine)),smoothstep(0,0.02,edge)*(1-coverage));'+needle);node.set_editor_property('code',new)
 errors=list(E.recompile_material(mat));assert not errors;sig,graph=W.graph_proof(N,mat);expected=json.loads(json.dumps(old['graph']).replace(old['parent'],mat.get_path_name()))
 for row in expected['nodes']:
  if row['node'].endswith(':MaterialExpressionCustom_3'):row['properties']['code']=new
 V.C.equal(graph,expected,'Only outside-coast optical distance cap differs');assert U.EditorAssetLibrary.save_loaded_asset(mat,False);mi=U.EditorAssetLibrary.duplicate_asset(old['material'],DEST+'/MI_Coast_'+label);E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False)
 record['candidates'][label]=dict(material=mi.get_path_name(),parent=mat.get_path_name(),signature=sig,compile_errors=errors,graph=graph,scope='Only exterior raw optical distance capped at existing uncovered 45m depth; actual nearer geometry remains. No home or lagoon cap.');N.write(H/'water-manifest.json',record);return dict(result='COAST_DEEP_CLAMP_PREPARED',material=mi.get_path_name())
