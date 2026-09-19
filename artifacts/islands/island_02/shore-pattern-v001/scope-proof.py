import json,copy
def verify(N,s,H):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');R=N.module('probe_production_water');assert s['selected']=='Pattern03'
 prepared=json.loads((H/'prepared3.json').read_text());mapping=prepared['materials'];expected=copy.deepcopy(s['before']);bindings=0
 for group in s['groups']:
  row=expected['actors'][group['actor']]['components'][group['component']]
  for key in ('materials','override_materials'):row[key]=[mapping.get(x,x) for x in row[key]]
  bindings+=sum(x in mapping for x in group['materials'])
 for src,path in mapping.items():
  original=s['materials'][src];mi=U.load_asset(path);parent=mi.get_editor_property('parent');assert W.graph_proof(N,U.load_asset(original['parent']))[0]==original['signature'];assert W.graph_proof(N,parent)[0]==prepared['proof'][src]['signature']
  for kind in ('scalar','vector','texture'):
   actual={str(n):R.encode(getattr(E,'get_material_instance_'+kind+'_parameter_value')(mi,n)) for n in getattr(E,'get_'+kind+'_parameter_names')(mi)};V.C.equal(actual,original['parameters'][kind],'All instance parameters retained')
 V.C.equal(O.observe(U,V),expected,'All593 actors exact except3 shore material bindings');assert bindings==3
 result=dict(result='SHORE_PATTERN_SCOPE_VERIFIED',actors=593,plants=1162,material_bindings=bindings,geometry_and_placements_exact=True,prepared_graphs_exact=True,instance_values_exact=True,accepted_cliff_material_unchanged=True,water_material_unchanged=True,whole_goal_accepted=False);N.write(H/'scope-proof.json',result);return result
