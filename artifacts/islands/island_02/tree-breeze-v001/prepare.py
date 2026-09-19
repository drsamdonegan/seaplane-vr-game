import json

CODE='''// Same source-local height and instance phase for wood and every leaf LOD.
// Preserve the existing root contact band (0..65cm), including its own WPO.
float h = saturate((P.z - 65.0) / 535.0);
float weight = h*h;
float phase = R*6.28318530718;
float x = 9.0*(0.75*sin(T*0.62+phase)+0.25*sin(T*1.10+phase*0.7));
float y = 3.0*sin(T*0.78+phase+0.9);
// World centimetres: norm <= sqrt(9^2+3^2)=9.487; no vertical movement.
return float3(x,y,0.0)*weight;
'''

def run(N,s,H,DEST):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');proof={}
 for src,original in s['materials'].items():
  if src in s['candidates']:continue
  assert W.graph_proof(N,U.load_asset(src))[0]==original['signature']
  path=DEST+'/'+src.split('.')[-1]+'_Breeze01';assert not U.EditorAssetLibrary.does_asset_exist(path);mat=U.EditorAssetLibrary.duplicate_asset(src,path);assert mat
  old=E.get_material_property_input_node(mat,U.MaterialProperty.MP_WORLD_POSITION_OFFSET);old_output=E.get_material_property_input_node_output_name(mat,U.MaterialProperty.MP_WORLD_POSITION_OFFSET)
  def node(cls,x,y):return E.create_material_expression(mat,cls,x,y)
  pos=node(U.MaterialExpressionPreSkinnedPosition,-1500,2600);clock=node(U.MaterialExpressionTime,-1500,2800);phase=node(U.MaterialExpressionPerInstanceRandom,-1500,3000);wind=node(U.MaterialExpressionCustom,-1000,2700);wind.set_editor_property('output_type',U.CustomMaterialOutputType.CMOT_FLOAT3);inputs=[]
  for name in ('P','T','R'):
   i=U.CustomInput();i.set_editor_property('input_name',U.Name(name));inputs.append(i)
  wind.set_editor_property('inputs',inputs);wind.set_editor_property('code',CODE);wind.set_editor_property('description','Coherent 10cm bounded crown sway; fixed root band')
  for n,pin in ((pos,'P'),(clock,'T'),(phase,'R')):assert E.connect_material_expressions(n,'',wind,pin)
  final=wind
  if old:
   final=node(U.MaterialExpressionAdd,-650,2500);assert E.connect_material_expressions(old,old_output,final,'A');assert E.connect_material_expressions(wind,'',final,'B')
  assert E.connect_material_property(final,'',U.MaterialProperty.MP_WORLD_POSITION_OFFSET)
  prior=float(mat.get_editor_property('max_world_position_offset_displacement'));mat.set_editor_property('max_world_position_offset_displacement',prior+10)
  errors=list(E.recompile_material(mat));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(mat,False)
  sig,graph=W.graph_proof(N,mat);norm=json.loads(json.dumps(graph).replace(mat.get_path_name(),src));nodes={n['node']:n for n in norm['nodes']}
  for row in original['graph']['nodes']:V.C.equal(nodes[row['node']],row,'Existing material nodes preserved')
  V.C.equal(norm['settings'],original['graph']['settings'],'Surface settings preserved')
  for prop,value in original['graph']['outputs'].items():
   if prop!='MP_WORLD_POSITION_OFFSET':V.C.equal(norm['outputs'][prop],value,'Original surface outputs preserved')
  for name,value in original['extra_outputs'].items():
   prop=getattr(U.MaterialProperty,name);n=E.get_material_property_input_node(mat,prop);actual=dict(node=n.get_path_name().replace(mat.get_path_name(),src) if n else None,output=E.get_material_property_input_node_output_name(mat,prop));V.C.equal(actual,value,'Alpha/AO/subsurface binding preserved')
  s['candidates'][src]=mat.get_path_name();proof[src]=dict(candidate=mat.get_path_name(),signature=sig,graph=graph,compile_errors=errors,prior_max_wpo=prior,max_wpo=prior+10)
  N.write(H/'prepared.json',dict(materials=s['candidates'],proof=proof,code=CODE,pilot_instances=s['pilot']['count'],max_added_displacement_cm=10))
 return dict(result='TREE_BREEZE_PREPARED',materials=len(s['candidates']),max_added_displacement_cm=10)
