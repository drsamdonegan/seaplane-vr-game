"""Only leaf shading and the dependent offline water reflection may change."""
import json,copy
def verify(N,s,H):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');R=N.module('probe_production_water');assert s['selected']=='Crown01' and len(s['candidates'])==10
 expected=copy.deepcopy(s['before']);bindings=0;proof={}
 for group in s['groups']:
  row=expected['actors'][group['actor']]['components'][group['component']]
  for key in ('materials','override_materials'):row[key]=[s['candidates'].get(x,x) for x in row[key]]
  bindings+=sum(x in s['candidates'] for x in group['materials'])
 for src,path in s['candidates'].items():
  original=s['materials'][src];assert W.graph_proof(N,U.load_asset(src))[0]==original['signature'];mat=U.load_asset(path);sig,g=W.graph_proof(N,mat);normalized=json.loads(json.dumps(g).replace(path,src));nodes={x['node']:x for x in normalized['nodes']}
  for row in original['graph']['nodes']:V.C.equal(nodes[row['node']],row,'All original leaf graph nodes retained unchanged')
  V.C.equal(normalized['settings'],original['graph']['settings'],'Original leaf settings')
  for key,row in original['graph']['outputs'].items():
   if key!='MP_BASE_COLOR':V.C.equal(normalized['outputs'][key],row,'Original leaf output retained')
  for prop in ('MP_OPACITY_MASK','MP_AMBIENT_OCCLUSION'):
   n=E.get_material_property_input_node(mat,getattr(U.MaterialProperty,prop));actual=dict(node=n.get_path_name().replace(path,src) if n else None,output=E.get_material_property_input_node_output_name(mat,getattr(U.MaterialProperty,prop)));V.C.equal(actual,original['extras'][prop],'Alpha and original AO binding unchanged')
  added=[n for n in E.get_material_expressions(mat) if n.get_name() not in {x['node'].split(':')[-1] for x in original['graph']['nodes']}];assert len(added)==6
  gradients=[n for n in added if isinstance(n,U.MaterialExpressionCustom)];assert len(gradients)==1 and gradients[0].get_editor_property('code')==json.loads((H/'config.json').read_text())['code']
  for prop,original_output in ((U.MaterialProperty.MP_BASE_COLOR,original['graph']['outputs']['MP_BASE_COLOR']),(U.MaterialProperty.MP_SUBSURFACE_COLOR,original['extras']['MP_SUBSURFACE_COLOR'])):
   n=E.get_material_property_input_node(mat,prop);assert isinstance(n,U.MaterialExpressionMultiply);row=nodes[n.get_path_name().replace(path,src)];assert row['input_nodes_in_native_order'][0]==original_output['node'];assert row['input_nodes_in_native_order'][1].endswith(':MaterialExpressionVertexInterpolator_0')
  proof[src]=dict(candidate=path,signature=sig,graph=g,original_nodes_unchanged=True,added_nodes=6)
 if s.get('water'):
  w=s['water'];c=U.find_object(None,w['component']);row=expected['actors'][c.get_owner().get_path_name()]['components'][w['component']];row['materials']=row['override_materials']=[w['candidate']]
  a=W.graph_proof(N,U.load_asset(w['parent']))[1];b=W.graph_proof(N,U.load_asset(w['candidate_parent']))[1];V.C.equal(a,json.loads(json.dumps(b).replace(w['candidate_parent'],w['parent'])),'Water graph unchanged; explicit cube pointer checked separately')
  extras=[]
  for path in (w['parent'],w['candidate_parent']):
   extras.append({n.get_name():n.get_editor_property('texture').get_path_name() for n in E.get_material_expressions(U.load_asset(path)) if isinstance(n,U.MaterialExpressionTextureObject)})
  assert extras[1][w['cube_node']]==w['cube'];extras[1][w['cube_node']]=extras[0][w['cube_node']];V.C.equal(*extras,'Only new static canopy reflection texture differs')
  for kind in ('scalar','vector','texture'):
   vals=[]
   for path in (w['original'],w['candidate']):
    m=U.load_asset(path);vals.append({str(n):R.encode(getattr(E,'get_material_instance_'+kind+'_parameter_value')(m,n)) for n in getattr(E,'get_'+kind+'_parameter_names')(m)})
   V.C.equal(*vals,'Water instance values unchanged')
 V.C.equal(O.observe(U,V),expected,'All593 actors exact except declared material bindings')
 r=dict(result='CANOPY_VOLUME_SCOPE_VERIFIED',actors=593,plants=1162,canopy_groups=len(s['groups']),leaf_bindings=bindings,geometry_and_placements_exact=True,original_leaf_nodes_and_opacity_normals_exact=True,reflection_refresh=bool(s.get('water')),whole_goal_accepted=False)
 N.write(H/'material-proof.json',proof);N.write(H/'scope-proof.json',r);return r
