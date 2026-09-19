"""Add an instance-local, vertex-evaluated crown shading gradient to copied leaf materials."""
import json

def run(N,s,H,DEST,first_only=False):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene')
 cfg=json.loads((H/'config.json').read_text());proof={}
 for src,original in s['materials'].items():
  if src in s['candidates']:continue
  assert W.graph_proof(N,U.load_asset(src))[0]==original['signature']
  path=DEST+'/'+src.split('.')[-1]+'_Crown01';assert not U.EditorAssetLibrary.does_asset_exist(path)
  mat=U.EditorAssetLibrary.duplicate_asset(src,path);assert mat
  base=E.get_material_property_input_node(mat,U.MaterialProperty.MP_BASE_COLOR);base_out=E.get_material_property_input_node_output_name(mat,U.MaterialProperty.MP_BASE_COLOR)
  trans=E.get_material_property_input_node(mat,U.MaterialProperty.MP_SUBSURFACE_COLOR);trans_out=E.get_material_property_input_node_output_name(mat,U.MaterialProperty.MP_SUBSURFACE_COLOR)
  pos=E.create_material_expression(mat,U.MaterialExpressionPreSkinnedPosition,-1500,1000)
  bounds=E.create_material_expression(mat,U.MaterialExpressionBounds,-1500,1200);bounds.set_editor_property('type',U.MaterialExpressionBoundsType.MEILB_INSTANCE_LOCAL)
  gradient=E.create_material_expression(mat,U.MaterialExpressionCustom,-1200,1000);gradient.set_editor_property('description','Soft crown interior attenuation; artistic approximation, not physical AO');gradient.set_editor_property('output_type',U.CustomMaterialOutputType.CMOT_FLOAT1)
  inputs=[]
  for key in ('P','Lo','Hi'):
   entry=U.CustomInput();entry.set_editor_property('input_name',U.Name(key));inputs.append(entry)
  gradient.set_editor_property('inputs',inputs);gradient.set_editor_property('code',cfg['code'])
  for node,output,pin in ((pos,'', 'P'),(bounds,'Min','Lo'),(bounds,'Max','Hi')):assert E.connect_material_expressions(node,output,gradient,pin),(node,output,pin)
  interp=E.create_material_expression(mat,U.MaterialExpressionVertexInterpolator,-900,1000);assert E.connect_material_expressions(gradient,'',interp,'VS')
  for source,output,prop,y in ((base,base_out,U.MaterialProperty.MP_BASE_COLOR,800),(trans,trans_out,U.MaterialProperty.MP_SUBSURFACE_COLOR,1000)):
   multiply=E.create_material_expression(mat,U.MaterialExpressionMultiply,-400,y);assert E.connect_material_expressions(source,output,multiply,'A');assert E.connect_material_expressions(interp,'',multiply,'B');assert E.connect_material_property(multiply,'',prop)
  errors=list(E.recompile_material(mat));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(mat,False)
  sig,graph=W.graph_proof(N,mat);normalized=json.loads(json.dumps(graph).replace(mat.get_path_name(),src));old_nodes={x['node']:x for x in original['graph']['nodes']};new_nodes={x['node']:x for x in normalized['nodes']}
  for key,row in old_nodes.items():V.C.equal(new_nodes[key],row,'Original leaf node unchanged')
  V.C.equal(normalized['settings'],original['graph']['settings'],'Original material settings unchanged')
  for key,row in original['graph']['outputs'].items():
   if key!='MP_BASE_COLOR':V.C.equal(normalized['outputs'][key],row,'Original normal, opacity, roughness and specular connections unchanged')
  mask=E.get_material_property_input_node(mat,U.MaterialProperty.MP_OPACITY_MASK).get_path_name().replace(mat.get_path_name(),src);assert mask==original['extras']['MP_OPACITY_MASK']['node']
  s['candidates'][src]=mat.get_path_name();proof[src]=dict(candidate=mat.get_path_name(),signature=sig,graph=graph,compile_errors=errors,bounds_type=str(bounds.get_editor_property('type')),original_node_count=len(old_nodes),added_nodes=len(new_nodes)-len(old_nodes))
  N.write(H/'prepared.json',dict(materials=s['candidates'],proof=proof,config=cfg))
  if first_only:break
 return dict(result='CANOPY_VOLUME_MATERIALS_PREPARED_UNASSIGNED',materials=len(s['candidates']))
