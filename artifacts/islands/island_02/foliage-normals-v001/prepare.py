import json

def run(N,s,H,DEST,first_only):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');cfg=json.loads((H/'config.json').read_text());proof={};completed=0
 for src,original in s['materials'].items():
  if src in s['candidates'] or (first_only and src.split('.')[-1]!=cfg['first_material']):continue
  assert W.graph_proof(N,U.load_asset(src))[0]==original['signature']
  path=DEST+'/'+src.split('.')[-1]+'_'+cfg['variant'];recover=U.EditorAssetLibrary.does_asset_exist(path)
  if recover:
   assert first_only and src.split('.')[-1]==cfg['first_material'] and not s['candidates']
   mat=U.load_asset(path);assert len(E.get_material_expressions(mat))==len(original['graph']['nodes'])+5
   assert not U.EditorAssetLibrary.find_package_referencers_for_asset(path,True)
  else:mat=U.EditorAssetLibrary.duplicate_asset(src,path)
  assert mat
  def node(cls,x,y):
   if recover:
    found=[n for n in E.get_material_expressions(mat) if n.get_class()==cls.static_class() and n.get_editor_property('material_expression_editor_x')==x and n.get_editor_property('material_expression_editor_y')==y]
    assert len(found)<=1
    if found:return found[0]
   return E.create_material_expression(mat,cls,x,y)
  old=E.get_material_property_input_node(mat,U.MaterialProperty.MP_NORMAL);output=E.get_material_property_input_node_output_name(mat,U.MaterialProperty.MP_NORMAL);assert old
  pos=node(U.MaterialExpressionPreSkinnedPosition,-1700,1700)
  bounds=node(U.MaterialExpressionBounds,-1700,1900);bounds.set_editor_property('type',U.MaterialExpressionBoundsType.MEILB_INSTANCE_LOCAL)
  def custom(code,names,x,y):
   n=node(U.MaterialExpressionCustom,x,y);n.set_editor_property('output_type',U.CustomMaterialOutputType.CMOT_FLOAT3);inputs=[]
   for name in names:
    i=U.CustomInput();i.set_editor_property('input_name',U.Name(name));inputs.append(i)
   n.set_editor_property('inputs',inputs);n.set_editor_property('code',code);return n
  radial=custom(cfg['radial_code'],['P','Lo','Hi'],-1400,1700)
  for expr,out,pin in ((pos,'','P'),(bounds,'Min','Lo'),(bounds,'Max','Hi')):assert E.connect_material_expressions(expr,out,radial,pin)
  interp=node(U.MaterialExpressionVertexInterpolator,-1100,1700);assert E.connect_material_expressions(radial,'',interp,'VS')
  transform=node(U.MaterialExpressionTransform,-1100,1450);transform.set_editor_property('transform_source_type',U.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_TANGENT);transform.set_editor_property('transform_type',U.MaterialVectorCoordTransform.TRANSFORM_WORLD);assert E.connect_material_expressions(old,output,transform,'')
  sign=node(U.MaterialExpressionTwoSidedSign,-1100,2000)
  mixed=custom(cfg['blend_code'],['N','R','S'],-700,1650)
  for expr,pin in ((transform,'N'),(interp,'R'),(sign,'S')):assert E.connect_material_expressions(expr,'',mixed,pin)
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
  completed+=1
  if first_only or completed>=3:break
 return dict(result='FOLIAGE_NORMALS_PREPARED',materials=len(s['candidates']))
