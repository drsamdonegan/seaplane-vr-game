"""Prove the retained change is material bindings, leaf pigment, water transmission and cube."""
import json,copy,gzip

def verify(N,s,H):
 U=N.U;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');R=N.module('probe_production_water');E=U.MaterialEditingLibrary
 def read(name):return json.loads((H/name).read_text())
 original=read('canopy-materials.json');palette=read('leaf-palette-prepared.json');expected=copy.deepcopy(s['before']);slots=0
 for src,row in original.items():assert W.graph_proof(N,U.load_asset(src))[0]==row['signature'],src
 for src,row in palette['proof'].items():assert W.graph_proof(N,U.load_asset(row['candidate']))[0]==row['signature'],src
 for group in read('canopy-groups.json'):
  row=expected['actors'][group['actor']]['components'][group['component']]
  slots+=sum(x in palette['materials'] for x in row['materials'])
  for field in ('materials','override_materials'):row[field]=[palette['materials'].get(x,x) if x else x for x in row[field]]
 w=s['water'];c=U.find_object(None,w['component']);row=expected['actors'][c.get_owner().get_path_name()]['components'][w['component']];row['materials']=row['override_materials']=[w['candidate']]
 V.C.equal(O.observe(U,V),expected,'All589 actors, poses, instance arrays and component fields exact except leaf/water materials')
 cfg=read('clear-water-config.json');base=read('water-graph.json');assert W.graph_proof(N,U.load_asset(cfg['prior_parent']))[0]==read('inspection.json')['water_signature']
 _,graph=W.graph_proof(N,U.load_asset(w['candidate_parent']));normalized=json.loads(json.dumps(graph).replace(graph['material'],base['material']))
 for node in normalized['nodes']:
  if node['node'].endswith(':MaterialExpressionCustom_5'):
   old=next(n for n in base['nodes'] if n['node']==node['node']);assert node['properties']['code']==cfg['candidate_code'];node['properties']['code']=old['properties']['code'];assert node['input_pin_names'][-1]=='P';node['input_pin_names'].pop();assert node['input_nodes_in_native_order'].pop()==base['material']+':MaterialExpressionWorldPosition_5';assert node['input_source_outputs'].pop()==dict(node=base['material']+':MaterialExpressionWorldPosition_5',output='XYZ',status='NATIVE_HELPER_RETURN')
 V.C.equal(normalized,base,'Water graph differs only in scoped absorption code, P input and refreshed static cube')
 # graph_proof does not encode TextureObject texture properties. Read them explicitly.
 objects=[]
 for path in (cfg['prior_parent'],w['candidate_parent']):
  objects.append({n.get_name():n.get_editor_property('texture').get_path_name() for n in E.get_material_expressions(U.load_asset(path)) if isinstance(n,U.MaterialExpressionTextureObject)})
 assert objects[0][w['cube_node']]=='/Game/SeaplaneVR/Islands/Island02/GrassCoverage_V1Trial/T_LagoonReflection07.T_LagoonReflection07';assert objects[1][w['cube_node']]==w['cube'];corrected=dict(objects[1]);corrected[w['cube_node']]=objects[0][w['cube_node']];V.C.equal(corrected,objects[0],'All texture-object pointers exact except refreshed cube08')
 for kind in ('scalar','vector','texture'):
  params=[]
  for path in (cfg['prior_material'],w['candidate']):
   m=U.load_asset(path);params.append({str(n):R.encode(getattr(E,'get_material_instance_'+kind+'_parameter_value')(m,n)) for n in getattr(E,'get_'+kind+'_parameter_names')(m)})
  V.C.equal(*params,'Unchanged water '+kind+' parameters')
 result=dict(result='LOOK_INTEGRATION_SCOPE_VERIFIED',actors=589,plants=1162,leaf_slots=slots,leaf_materials=10,original_materials_exact=len(original),water_local_radius_m=[240,320],home_formula_unchanged=True,geometry_and_instance_transforms_exact=True,water_graph_signature=W.graph_proof(N,U.load_asset(w['candidate_parent']))[0],texture_objects=objects,whole_goal_accepted=False)
 N.write(H/'scope-proof.json',result);return result
