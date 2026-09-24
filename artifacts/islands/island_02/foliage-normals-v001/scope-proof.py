"""Only leaf shading and the dependent offline water reflection may change."""
import json,copy
def verify(N,s,H):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');R=N.module('probe_production_water');assert s['selected']=='Normals01' and len(s['candidates'])==10
 expected=copy.deepcopy(s['before']);bindings=0;proof={}
 for group in s['groups']:
  row=expected['actors'][group['actor']]['components'][group['component']]
  for key in ('materials','override_materials'):row[key]=[s['candidates'].get(x,x) for x in row[key]]
  bindings+=sum(x in s['candidates'] for x in group['materials'])
 for src,path in s['candidates'].items():
  original=s['materials'][src];assert W.graph_proof(N,U.load_asset(src))[0]==original['signature'];mat=U.load_asset(path);sig,g=W.graph_proof(N,mat);normalized=json.loads(json.dumps(g).replace(path,src));nodes={x['node']:x for x in normalized['nodes']}
  for row in original['graph']['nodes']:V.C.equal(nodes[row['node']],row,'All original leaf graph nodes retained unchanged')
  settings=dict(normalized['settings']);settings['tangent_space_normal']=True;V.C.equal(settings,original['graph']['settings'],'Only normal coordinate setting changes')
  for key,row in original['graph']['outputs'].items():
   if key!='MP_NORMAL':V.C.equal(normalized['outputs'][key],row,'All non-normal leaf outputs exact')
  extra_outputs={}
  for prop in ('MP_OPACITY_MASK','MP_AMBIENT_OCCLUSION','MP_SUBSURFACE_COLOR'):
   outputs=[]
   for target in (U.load_asset(src),mat):
    n=E.get_material_property_input_node(target,getattr(U.MaterialProperty,prop));outputs.append(dict(node=n.get_path_name().replace(path,src) if n else None,output=E.get_material_property_input_node_output_name(target,getattr(U.MaterialProperty,prop))))
   V.C.equal(*outputs,'Explicit alpha mask/AO/subsurface output binding exact');extra_outputs[prop]=outputs[1]
  prepared=json.loads((H/'prepared.json').read_text())['proof'][src];assert sig==prepared['signature'],'Prepared graph preserved'
  added=[n for n in E.get_material_expressions(mat) if n.get_name() not in {x['node'].split(':')[-1] for x in original['graph']['nodes']}];assert len(added)==7
  cfg=json.loads((H/'config.json').read_text());codes=sorted(n.get_editor_property('code') for n in added if isinstance(n,U.MaterialExpressionCustom));assert codes==sorted([cfg['radial_code'],cfg['blend_code']])
  transform=next(n for n in added if isinstance(n,U.MaterialExpressionTransform));assert transform.get_editor_property('transform_source_type')==U.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_TANGENT;assert transform.get_editor_property('transform_type')==U.MaterialVectorCoordTransform.TRANSFORM_WORLD
  bounds=next(n for n in added if isinstance(n,U.MaterialExpressionBounds));assert bounds.get_editor_property('type')==U.MaterialExpressionBoundsType.MEILB_INSTANCE_LOCAL
  proof[src]=dict(candidate=path,signature=sig,graph=g,original_nodes_unchanged=True,added_nodes=7,only_normal_output_changed=True,extra_outputs=extra_outputs)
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
 r=dict(result='FOLIAGE_NORMALS_SCOPE_VERIFIED',actors=593,plants=1162,canopy_groups=len(s['groups']),leaf_bindings=bindings,geometry_and_placements_exact=True,original_leaf_nodes_and_opacity_exact=True,normal_output_declared_change=True,reflection_refresh=bool(s.get('water')),whole_goal_accepted=False)
 N.write(H/'material-proof.json',proof);N.write(H/'scope-proof.json',r);return r
