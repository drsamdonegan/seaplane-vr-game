"""The four submerged reef groups may change one material binding each."""
import json,copy

def verify(N,s,H):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit')
 assert s['selected']=='StoneDepth01' and not s.get('water_hidden') and 'refraction_before' not in s
 prepared=json.loads((H/'StoneDepth01-prepared.json').read_text());mapping=prepared['materials'];assert len(mapping)==1
 expected=copy.deepcopy(s['before']);bindings=0;proof={}
 for group in s['groups']:
  row=expected['actors'][group['actor']]['components'][group['component']]
  for key in ('materials','override_materials'):row[key]=[mapping.get(x,x) for x in row[key]]
  bindings+=sum(x in mapping for x in group['materials'])
 assert bindings==4
 for src,path in mapping.items():
  original=s['materials'][src];assert W.graph_proof(N,U.load_asset(src))[0]==original['signature'];mat=U.load_asset(path);sig,g=W.graph_proof(N,mat);assert sig==prepared['proof'][src]['signature']
  normalized=json.loads(json.dumps(g).replace(path,src));nodes={x['node']:x for x in normalized['nodes']};patches=prepared['config']['materials'][src]['patches'];changed={x['node'] for x in patches}
  assert len(g['nodes'])==len(original['graph']['nodes'])==18
  for row in original['graph']['nodes']:
   if row['node'].split(':')[-1] not in changed:V.C.equal(nodes[row['node']],row,'Every unpatched node exact')
  for key in ('settings','outputs'):V.C.equal(normalized[key],original['graph'][key],'Settings and output bindings exact')
  actual={x.get_name():x for x in E.get_material_expressions(mat)}
  for patch in patches:
   value=actual[patch['node']].get_editor_property(patch['property'])
   if isinstance(value,float):assert abs(value-patch['after'])<1e-7
   else:assert value==patch['after']
  for prop in ('MP_OPACITY_MASK','MP_AMBIENT_OCCLUSION','MP_SUBSURFACE_COLOR'):
   bindings_out=[]
   for target in (U.load_asset(src),mat):
    n=E.get_material_property_input_node(target,getattr(U.MaterialProperty,prop));bindings_out.append(dict(node=n.get_path_name().replace(path,src) if n else None,output=E.get_material_property_input_node_output_name(target,getattr(U.MaterialProperty,prop))))
   V.C.equal(*bindings_out,'Additional material output bindings exact')
  proof[src]=dict(candidate=path,signature=sig,graph=g,patches=patches)
 V.C.equal(O.observe(U,V),expected,'All593 actors exact except four reef material bindings')
 r=dict(result='SHORE_INTEGRATION_SCOPE_VERIFIED',actors=593,reef_stones=599,material_bindings=4,geometry_collision_placements_exact=True,water_trees_cliffs_beach_jetty_home_exact=True,whole_goal_accepted=False)
 N.write(H/'material-proof.json',proof);N.write(H/'scope-proof.json',r);return r
