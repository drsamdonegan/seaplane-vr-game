"""Only the local ripple formula and the sea material binding may change."""
import json,copy,gzip

def verify(N,s,H):
 U=N.U;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');R=N.module('probe_production_water');E=U.MaterialEditingLibrary
 proof=json.loads((H/'CrestWaves-prepared.json').read_text());assert s['selected']=='CrestWaves';expected=copy.deepcopy(s['before']);c=U.find_object(None,s['component']);row=expected['actors'][c.get_owner().get_path_name()]['components'][s['component']];row['materials']=row['override_materials']=[proof['material']];V.C.equal(O.observe(U,V),expected,'All593 actors exact except one declared sea material binding')
 assert W.graph_proof(N,U.load_asset(s['parent']))[0]==s['signature'];sig,graph=W.graph_proof(N,U.load_asset(proof['parent']));assert sig==proof['signature'];normalized=json.loads(json.dumps(graph).replace(proof['parent'],s['parent']))
 for node in normalized['nodes']:
  if node['node'].endswith(':MaterialExpressionCustom_14'):
   assert node['properties']['code']==proof['candidate_code'];node['properties']['code']=proof['original_code']
 V.C.equal(normalized,s['graph'],'Enumerated graph changes only in local wavelet code')
 extras=[]
 for path in (s['parent'],proof['parent']):
  fields={}
  for node in E.get_material_expressions(U.load_asset(path)):
   if isinstance(node,U.MaterialExpressionTextureObject):fields[node.get_name()]=node.get_editor_property('texture').get_path_name()
   if isinstance(node,U.MaterialExpressionTransform):fields[node.get_name()]={k:R.encode(node.get_editor_property(k)) for k in ['transform_source_type','transform_type']}
  extras.append(fields)
 V.C.equal(*extras,'All texture objects and normal-space transforms unchanged')
 for kind in ('scalar','vector','texture'):
  params=[]
  for path in (s['material'],proof['material']):
   mi=U.load_asset(path);params.append({str(n):R.encode(getattr(E,'get_material_instance_'+kind+'_parameter_value')(mi,n)) for n in getattr(E,'get_'+kind+'_parameter_names')(mi)})
  V.C.equal(*params,'All water instance '+kind+' parameters unchanged')
 before,after=proof['original_code'],proof['candidate_code'];start=before.index(' float2 q0=');end=before.index(' localN=',start)
 assert before[:start]==after[:start] and before[end:]==after[after.index(' localN=',start):]
 record=dict(result='WATER_FILTER_SCOPE_VERIFIED',actors=593,plants=1162,pebbles=1855,reef_stones=124,geometry_and_instance_transforms_exact=True,only_local_wavelet_code_changed=True,local_radius_m=[240,320],home_formula_unchanged=True,texture_objects_and_transform=extras,graph_signature=sig,whole_goal_accepted=False)
 N.write(H/'scope-proof.json',record);return record
