"""Test source-bough normal orientation across front/back faces; near leaves stay exact."""
def prepare(N,s,DEST,out):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');mapping={};proof={}
 for src,row in s['materials'].items():
  if row['outputs']['MP_OPACITY_MASK']['output']!='A':continue
  path=DEST+'/'+U.load_asset(src).get_name()+'_Backface01';assert not U.EditorAssetLibrary.does_asset_exist(path);m=U.EditorAssetLibrary.duplicate_asset(src,path);assert m
  old=E.get_material_property_input_node(m,U.MaterialProperty.MP_NORMAL);port=E.get_material_property_input_node_output_name(m,U.MaterialProperty.MP_NORMAL);assert old
  sign=E.create_material_expression(m,U.MaterialExpressionTwoSidedSign);node=E.create_material_expression(m,U.MaterialExpressionMultiply);assert sign and node;assert E.connect_material_expressions(old,port,node,'A');assert E.connect_material_expressions(sign,'',node,'B');assert E.connect_material_property(node,'',U.MaterialProperty.MP_NORMAL)
  errors=list(E.recompile_material(m));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(m,False);sig,graph=W.graph_proof(N,m);mapping[src]=m.get_path_name();proof[m.get_path_name()]=dict(signature=sig,graph=graph,compile_errors=errors,source=src,added_nodes=[sign.get_name(),node.get_name()])
 assert mapping;s['candidate']=mapping;N.write(out/'candidate-graphs.json',proof);N.write(__import__('pathlib').Path(__file__).parent/'normal-trial.json',dict(materials=mapping,proof=proof,scope='Far bough card materials only: cancel automatic backface world-normal flip, because atlas normals encode original leaf orientation. Explicit trial; no evidence of improvement until native comparison. Near leaves, albedo, subsurface, roughness, alpha coverage, geometry and roots unchanged.'));return dict(result='LEAF_SHADE1_BACKFACE_TRIAL_PREPARED',materials=mapping)
