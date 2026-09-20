"""Optical response for the real shallower rock shelf; serial official Unreal MCP."""
from pathlib import Path
import json
H=Path(__file__).parent;DEST='/Game/SeaplaneVR/Islands/Island02/CoastTransition_V1Trial'
def prepare(N,s,out,label='ClearShelf03',low=300,high=900):
 U=N.U;E=U.MaterialEditingLibrary;V=N.module('make_navigation_scene');W=N.module('new_island_water_native');record=json.loads((H/'water-manifest.json').read_text());base=record['candidates']['CoastExtinction02']
 assert label not in record['candidates'] and not U.EditorAssetLibrary.does_asset_exist(DEST+'/M_'+label)
 mat=U.EditorAssetLibrary.duplicate_asset(base['parent'],DEST+'/M_'+label);node=U.find_object(None,mat.get_path_name()+':MaterialExpressionCustom_3');code=node.get_editor_property('code');old='smoothstep(150,450,raw.x)';assert code.count(old)==1;code=code.replace(old,f'smoothstep({low},{high},raw.x)');node.set_editor_property('code',code)
 errors=list(E.recompile_material(mat));assert not errors;sig,graph=W.graph_proof(N,mat);expected=json.loads(json.dumps(base['graph']).replace(base['parent'],mat.get_path_name()))
 for row in expected['nodes']:
  if row['node'].endswith(':MaterialExpressionCustom_3'):row['properties']['code']=code
 V.C.equal(graph,expected,'Only exterior vertical transition range differs from CoastExtinction02');assert U.EditorAssetLibrary.save_loaded_asset(mat,False)
 mi=U.EditorAssetLibrary.duplicate_asset(base['material'],DEST+'/MI_'+label);E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False)
 record['candidates'][label]=dict(material=mi.get_path_name(),parent=mat.get_path_name(),signature=sig,compile_errors=errors,graph=graph,production_accepted=False,scope=f'Exterior depth response {low/100:g}-{high/100:g}m; existing production atlas/lagoon/passage formulas retained.')
 N.write(H/'water-manifest.json',record);return dict(result='CLEAR_SHELF_WATER_SAVED_UNASSIGNED',material=mi.get_path_name())
