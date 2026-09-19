import json

def run(N,s,H,DEST,first_only):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');cfg=json.loads((H/'config.json').read_text());proof={}
 for src,original in s['materials'].items():
  if src in s['candidates'] or (first_only and src.split('.')[-1]!=cfg['first_material']):continue
  assert W.graph_proof(N,U.load_asset(src))[0]==original['signature']
  path=DEST+'/'+src.split('.')[-1]+'_'+cfg['variant'];assert not U.EditorAssetLibrary.does_asset_exist(path);mat=U.EditorAssetLibrary.duplicate_asset(src,path);assert mat
  old=E.get_material_property_input_node(mat,U.MaterialProperty.MP_NORMAL);output=E.get_material_property_input_node_output_name(mat,U.MaterialProperty.MP_NORMAL);assert old
  pos=E.create_material_expression(mat,U.MaterialExpressionPreSkinnedPosition,-1700,1700)
  bounds=E.create_material_expression(mat,U.MaterialExpressionBounds,-1700,1900);bounds.set_editor_property('type',U.MaterialExpressionBoundsType.MEILB_INSTANCE_LOCAL)
  def custom(code,names,x,y):
   n=E.create_material_expression(mat,U.MaterialExpressionCustom,x,y);n.set_editor_property('output_type',U.CustomMaterialOutputType.CMOT_FLOAT3);inputs=[]
   for name in names:
    i=U.CustomInput();i.set_editor_property('input_name',U.Name(name));inputs.append(i)
   n.set_editor_property('inputs',inputs);n.set_editor_property('code',code);return n
  radial=custom(cfg['radial_code'],['P','Lo','Hi'],-1400,1700)
  for node,out,pin in ((pos,'','P'),(bounds,'Min','Lo'),(bounds,'Max','Hi')):assert E.connect_material_expressions(node,out,radial,pin)
  interp=E.create_material_expression(mat,U.MaterialExpressionVertexInterpolator,-1100,1700);assert E.connect_material_expressions(radial,'',interp,'VS')
  transform=E.create_material_expression(mat,U.MaterialExpressionTransform,-1100,1450);transform.set_editor_property('transform_source_type',U.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_TANGENT);transform.set_editor_property('transform_type',U.MaterialVectorCoordTransform.TRANSFORM_WORLD);assert E.connect_material_expressions(old,output,transform,'Input')
  sign=E.create_material_expression(mat,U.MaterialExpressionTwoSidedSign,-1100,2000)
  mixed=custom(cfg['blend_code'],['N','R','S'],-700,1650)
  for node,pin in ((transform,'N'),(interp,'R'),(sign,'S')):assert E.connect_material_expressions(node,'',mixed,pin)
  mat.set_editor_property('tangent_space_normal',False);assert E.connect_material_property(mixed,'',U.MaterialProperty.MP_NORMAL)
  errors=list(E.recompile_material(mat));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(mat,False)
  sig,g=W.graph_proof(N,mat);norm=json.loads(json.dumps(g).replace(mat.get_path_name(),src));old_nodes={x['node']:x for x in original['graph']['nodes']};new_nodes={x['node']:x for x in norm['nodes']}
  for key,row in old_nodes.items():V.C.equal(new_nodes[key],row,'Original leaf nodes exact')
  settings=dict(norm['settings']);settings['tangent_space_normal']=True;V.C.equal(settings,original['graph']['settings'],'Only tangent_space_normal setting changes')
  for key,row in original['graph']['outputs'].items():
   if key!='MP_NORMAL':V.C.equal(norm['outputs'][key],row,'Only normal output changes')
  s['candidates'][src]=mat.get_path_name();proof[src]=dict(candidate=mat.get_path_name(),signature=sig,graph=g,compile_errors=errors,original_node_count=len(old_nodes),added_nodes=len(new_nodes)-len(old_nodes),transform_source=str(transform.get_editor_property('transform_source_type')),transform_destination=str(transform.get_editor_property('transform_type')),bounds_type=str(bounds.get_editor_property('type')))
  if (H/'prepared.json').exists():proof={**json.loads((H/'prepared.json').read_text())['proof'],**proof}
  N.write(H/'prepared.json',dict(materials=s['candidates'],proof=proof,config=cfg))
  if first_only:break
 return dict(result='FOLIAGE_NORMALS_PREPARED',materials=len(s['candidates']))
