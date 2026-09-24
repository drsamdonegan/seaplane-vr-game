import json

CODE='''// All wave inputs are uniform material expressions, evaluated outside vertex work.
float h=saturate((P.z-65.0)/535.0);
// Diamond phase basis has abs(a)+abs(b)==1; no per-vertex trig.
float a=abs(frac(R)*4.0-2.0)-1.0;
float b=abs(frac(R+0.25)*4.0-2.0)-1.0;
float x=9.0*(0.75*(S0*a+C0*b)+0.25*(S1*a+C1*b));
float y=3.0*(S2*a+C2*b);
return float3(x,y,0.0)*h*h;
'''

def run(N,s,H,DEST):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');proof=json.loads((H/'prepared.json').read_text())['proof'];completed=0
 for src,original in s['materials'].items():
  if src in s['candidates']:continue
  assert W.graph_proof(N,U.load_asset(src))[0]==original['signature']
  stem=src.split('.')[-1];stem=stem+'_'+src.split('/')[-2] if stem=='M_Island02_ClusterBranches' and '/BoughCrown_V6/' not in src else stem;path=DEST+'/'+stem+'_Breeze02'
  if U.EditorAssetLibrary.does_asset_exist(path):
   assert src.split('.')[-1]=='M_Root04' and not s['candidates'];mat=U.load_asset(path);assert not U.EditorAssetLibrary.find_package_referencers_for_asset(path,True)
   names={x['node'].split(':')[-1] for x in original['graph']['nodes']}
   for n in list(E.get_material_expressions(mat)):
    if n.get_name() not in names:E.delete_material_expression(mat,n)
   V.C.equal(json.loads(json.dumps(W.graph_proof(N,mat)[1]).replace(mat.get_path_name(),src)),original['graph'],'Inspected partial reset to original graph')
  else:mat=U.EditorAssetLibrary.duplicate_asset(src,path)
  assert mat
  old=E.get_material_property_input_node(mat,U.MaterialProperty.MP_WORLD_POSITION_OFFSET);old_output=E.get_material_property_input_node_output_name(mat,U.MaterialProperty.MP_WORLD_POSITION_OFFSET)
  def node(cls,x,y):return E.create_material_expression(mat,cls,x,y)
  pos=node(U.MaterialExpressionPreSkinnedPosition,-1500,2600);clock=node(U.MaterialExpressionTime,-1500,2800);phase=node(U.MaterialExpressionPerInstanceRandom,-1500,3000);wind=node(U.MaterialExpressionCustom,-1000,2700);wind.set_editor_property('output_type',U.CustomMaterialOutputType.CMOT_FLOAT3);inputs=[]
  for name in ('P','R','S0','C0','S1','C1','S2','C2'):
   i=U.CustomInput();i.set_editor_property('input_name',U.Name(name));inputs.append(i)
  wind.set_editor_property('inputs',inputs);wind.set_editor_property('code',CODE);wind.set_editor_property('description','Coherent 10cm bounded crown sway; fixed root band')
  for n,pin in ((pos,'P'),(phase,'R')):assert E.connect_material_expressions(n,'',wind,pin)
  for index,freq in enumerate((.62,1.10,.78)):
   mul=node(U.MaterialExpressionMultiply,-1900,3200+index*300);mul.set_editor_property('const_b',freq);assert E.connect_material_expressions(clock,'',mul,'A')
   for letter,cls in (('S',U.MaterialExpressionSine),('C',U.MaterialExpressionCosine)):
    wave=node(cls,-1500,3200+index*300+(100 if letter=='C' else 0));wave.set_editor_property('period',6.28318530718);assert E.connect_material_expressions(mul,'',wave,'');assert E.connect_material_expressions(wave,'',wind,letter+str(index))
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
  completed+=1
  N.write(H/'prepared.json',dict(materials=s['candidates'],proof=proof,code=CODE,pilot_instances=s['pilot']['count'],max_added_displacement_cm=10))
  if completed>=3:break
 return dict(result='TREE_BREEZE_PREPARED',materials=len(s['candidates']),max_added_displacement_cm=10)
