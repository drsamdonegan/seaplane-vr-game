"""Depth component isolation through official Unreal MCP only."""
from pathlib import Path
import json
H=Path(__file__).parent;DEST='/Game/SeaplaneVR/Islands/Island02/CoastDepth_V1Trial'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def components(N,s,out):
 U=N.U;E=U.MaterialEditingLibrary;V=N.module('make_navigation_scene');W=N.module('new_island_water_native');record=read(H/'water-manifest.json');base=record['candidates']['RayCoast02']
 for label,result in [('VerticalOnly','float2(raw.x,4500)'),('RayOnly','float2(4500,raw.y)')]:
  assert label not in record['candidates'];assert not U.EditorAssetLibrary.does_asset_exist(DEST+'/M_'+label);mat=U.EditorAssetLibrary.duplicate_asset(base['parent'],DEST+'/M_'+label);node=U.find_object(None,mat.get_path_name()+':MaterialExpressionCustom_3');original=node.get_editor_property('code');code=original[:original.index('return lerp(raw,')]+'return '+result+';';node.set_editor_property('code',code)
  errors=list(E.recompile_material(mat));assert not errors;sig,graph=W.graph_proof(N,mat);expected=json.loads(json.dumps(base['graph']).replace(base['parent'],mat.get_path_name()))
  for row in expected['nodes']:
   if row['node'].endswith(':MaterialExpressionCustom_3'):row['properties']['code']=code
  V.C.equal(graph,expected,'Only raw depth components differ');assert U.EditorAssetLibrary.save_loaded_asset(mat,False);mi=U.EditorAssetLibrary.duplicate_asset(base['material'],DEST+'/MI_'+label);E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False);record['candidates'][label]=dict(material=mi.get_path_name(),parent=mat.get_path_name(),signature=sig,compile_errors=errors,graph=graph,diagnostic_only=True)
 N.write(H/'water-manifest.json',record);return dict(result='COAST_DEPTH_COMPONENTS_SAVED')

def extinction(N,s,out):
 U=N.U;E=U.MaterialEditingLibrary;V=N.module('make_navigation_scene');W=N.module('new_island_water_native');record=read(H/'water-manifest.json');base=record['candidates']['RayCoast02'];label='CoastExtinction01';assert label not in record['candidates'];assert not U.EditorAssetLibrary.does_asset_exist(DEST+'/M_'+label)
 mat=U.EditorAssetLibrary.duplicate_asset(base['parent'],DEST+'/M_'+label);node=U.find_object(None,mat.get_path_name()+':MaterialExpressionCustom_3');original=node.get_editor_property('code');needle='return lerp(raw,';assert original.count(needle)==1
 code=original.replace(needle,'raw.x=lerp(raw.x,4500,smoothstep(150,450,raw.x)*smoothstep(0,0.02,edge)*(1-coverage));return lerp(raw,');node.set_editor_property('code',code)
 errors=list(E.recompile_material(mat));assert not errors;sig,graph=W.graph_proof(N,mat);expected=json.loads(json.dumps(base['graph']).replace(base['parent'],mat.get_path_name()))
 for row in expected['nodes']:
  if row['node'].endswith(':MaterialExpressionCustom_3'):row['properties']['code']=code
 V.C.equal(graph,expected,'Only exterior vertical optical response differs');assert U.EditorAssetLibrary.save_loaded_asset(mat,False);mi=U.EditorAssetLibrary.duplicate_asset(base['material'],DEST+'/MI_'+label);E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False);record['candidates'][label]=dict(material=mi.get_path_name(),parent=mat.get_path_name(),signature=sig,compile_errors=errors,graph=graph,diagnostic_only=False,production_accepted=False,scope='Exterior vertical-depth response blends1.5-4.5m to deep value; ray length, full lagoon/passage coverage and home unchanged.');N.write(H/'water-manifest.json',record);return dict(result='COAST_EXTINCTION_TRIAL_SAVED')

def water_only(N,s,out):
 U=N.U;E=U.MaterialEditingLibrary;V=N.module('make_navigation_scene');W=N.module('new_island_water_native');record=read(H/'water-manifest.json');base=record['candidates']['CoastExtinction01'];label='CoastExtinction02';assert label not in record['candidates'];assert not U.EditorAssetLibrary.does_asset_exist(DEST+'/M_'+label)
 proof=read(H/'baseline.json')['saved'];production=U.load_asset(proof['parent']);old_texture=U.find_object(None,production.get_path_name()+':MaterialExpressionTextureSample_1').get_editor_property('texture');assert old_texture.get_path_name()=='/Game/SeaplaneVR/Islands/Island02/BedApron_V1Trial/T_EntranceApron01_Bathymetry.T_EntranceApron01_Bathymetry'
 mat=U.EditorAssetLibrary.duplicate_asset(base['parent'],DEST+'/M_'+label);tex_node=U.find_object(None,mat.get_path_name()+':MaterialExpressionTextureSample_1');before_texture=tex_node.get_editor_property('texture').get_path_name();tex_node.set_editor_property('texture',old_texture);errors=list(E.recompile_material(mat));assert not errors;sig,graph=W.graph_proof(N,mat);expected=json.loads(json.dumps(base['graph']).replace(base['parent'],mat.get_path_name()).replace(before_texture,old_texture.get_path_name()));V.C.equal(graph,expected,'Only return to delivered bathymetry for existing geometry')
 assert U.EditorAssetLibrary.save_loaded_asset(mat,False);mi=U.EditorAssetLibrary.duplicate_asset(base['material'],DEST+'/MI_'+label);E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False)
 prod_sig,prod_graph=W.graph_proof(N,production);normalized=json.loads(json.dumps(prod_graph).replace(production.get_path_name(),mat.get_path_name()));changed=[]
 for old,new in zip(normalized['nodes'],graph['nodes']):
  if old!=new:
   assert old['node']==new['node'];key=old['node'].split(':')[-1];assert key in ['MaterialExpressionCustom_3','MaterialExpressionCustom_19','MaterialExpressionCustom_22'];old['properties']['code']=new['properties']['code'];assert old==new;changed.append(key)
 V.C.equal(normalized,graph,'Exactly three production optical custom codes differ');assert len(changed)==3
 record['candidates'][label]=dict(material=mi.get_path_name(),parent=mat.get_path_name(),signature=sig,compile_errors=errors,graph=graph,diagnostic_only=False,production_accepted=False,source_production=production.get_path_name(),production_signature=prod_sig,production_changed_nodes=changed,scope='Existing production geometry/depth atlas; three outer-coast optical corrections only.');N.write(H/'water-manifest.json',record);return dict(result='COAST_WATER_ONLY_TRIAL_SAVED',production_changed_nodes=changed)
