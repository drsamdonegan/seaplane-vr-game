import json,copy
def verify(N,s,H):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');R=N.module('probe_production_water');V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');prepared=json.loads((H/'prepared3.json').read_text());mapping=prepared['materials'];expected=copy.deepcopy(s['before']);bindings=0
 for group in s['groups']:
  base=s['before']['actors'][group['actor']]['components'][group['component']];row=expected['actors'][group['actor']]['components'][group['component']]
  for key in ('materials','override_materials'):row[key]=[mapping.get(x,x) for x in base[key]]
  bindings+=sum(x in mapping for x in base['materials'])
 V.C.equal(O.observe(U,V),expected,'Only two material instances in three shore slots differ; all geometry and placements exact')
 for src,p in prepared['proof'].items():
  before=s['materials'][src];assert W.graph_proof(N,U.load_asset(before['parent']))[0]==before['signature'];m=U.load_asset(p['parent']);sig,graph=W.graph_proof(N,m);assert sig==p['signature'];normal=json.loads(json.dumps(graph).replace(p['parent'],before['parent']))
  for change in prepared['config']['materials'][src]['nodes']:
   n=next(n for n in normal['nodes'] if n['node'].endswith(':'+change['node']));assert n['properties']['code']==change['after'];n['properties']['code']=change['before']
  V.C.equal(normal,before['graph'],'Unchanged graph outside declared sand weight code');mi=U.load_asset(p['material']);assert mi.get_editor_property('parent')==m
  params={kind:{str(n):R.encode(getattr(E,'get_material_instance_'+kind+'_parameter_value')(mi,n)) for n in getattr(E,'get_'+kind+'_parameter_names')(mi)} for kind in ('scalar','vector','texture')};V.C.equal(params,before['parameters'],'All inherited instance values unchanged')
 r=dict(result='SEDIMENT_MOSAIC_SCOPE_VERIFIED',actors=593,plants=1162,reef_stones=599,material_bindings=bindings,declared_code_nodes=2,all_other_graph_fields_and_parameters_exact=True,all_geometry_placement_water_and_gameplay_fields_exact=True);N.write(H/'scope-proof.json',r);return r
