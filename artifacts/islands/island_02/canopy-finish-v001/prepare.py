"""Attenuate excessive single-leaf normal relief; all other graph fields exact."""
import json

def run(N,s,H,DEST):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');completed=0
 proof=json.loads((H/'prepared.json').read_text()) if (H/'prepared.json').exists() else dict(materials={},proof={})
 for src,original in s['materials'].items():
  if src in s['candidates'] or not any('T_Crown_Leaves_Normal.' in t for t in original['textures'].values()):continue
  assert W.graph_proof(N,U.load_asset(src))[0]==original['signature']
  dest=DEST+'/'+src.split('.')[-1]+'_Surface01';assert not U.EditorAssetLibrary.does_asset_exist(dest)
  mat=U.EditorAssetLibrary.duplicate_asset(src,dest);assert mat
  textures=[n for n in E.get_material_expressions(mat) if isinstance(n,U.MaterialExpressionTextureSample) and n.get_editor_property('texture') and 'T_Crown_Leaves_Normal.' in n.get_editor_property('texture').get_path_name()];assert len(textures)==1;tex=textures[0]
  targets=[n for n in E.get_material_expressions(mat) if isinstance(n,U.MaterialExpressionTransform) and tex in list(E.get_inputs_for_material_expression(mat,n))];assert len(targets)==1
  detail=E.create_material_expression(mat,U.MaterialExpressionCustom,-1900,1800);detail.set_editor_property('output_type',U.CustomMaterialOutputType.CMOT_FLOAT3);i=U.CustomInput();i.set_editor_property('input_name',U.Name('N'));detail.set_editor_property('inputs',[i]);detail.set_editor_property('code','return normalize(float3(N.xy*0.35,lerp(1.0,N.z,0.35)));');detail.set_editor_property('description','Thin leaf surface: retain vein relief, soften steep scanned edge normals')
  assert E.connect_material_expressions(tex,'RGB',detail,'N');assert E.connect_material_expressions(detail,'',targets[0],'')
  errors=list(E.recompile_material(mat));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(mat,False)
  sig,graph=W.graph_proof(N,mat);normalized=json.loads(json.dumps(graph).replace(mat.get_path_name(),src));nodes={n['node']:n for n in normalized['nodes']};target=targets[0].get_name()
  for row in original['graph']['nodes']:
   if row['node'].split(':')[-1]!=target:V.C.equal(nodes[row['node']],row,'Every other original material node exact')
  V.C.equal(normalized['outputs'],original['graph']['outputs'],'Every original output exact');V.C.equal(normalized['settings'],original['graph']['settings'],'Material settings exact')
  for name,value in original['extra_outputs'].items():
   prop=getattr(U.MaterialProperty,name);n=E.get_material_property_input_node(mat,prop);actual=dict(node=n.get_path_name().replace(mat.get_path_name(),src) if n else None,output=E.get_material_property_input_node_output_name(mat,prop));V.C.equal(actual,value,'Mask/AO/subsurface exact')
  s['candidates'][src]=mat.get_path_name();proof['materials'][src]=mat.get_path_name();proof['proof'][src]=dict(signature=sig,graph=graph,changed_original_node=target,new_node=detail.get_name(),compile_errors=errors,normal_strength=.35)
  N.write(H/'prepared.json',proof);completed+=1
  if completed==3:break
 return dict(result='CANOPY_SURFACE01_PREPARED_UNASSIGNED',materials=len(s['candidates']),new_per_pixel_texture_samples=0)
