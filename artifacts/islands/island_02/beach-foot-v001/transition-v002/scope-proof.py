"""Verify the contact material copies and narrowly scoped world changes."""
import json,copy
def verify(N,s,H):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');R=N.module('probe_production_water');O=N.module('assign_production_cockpit');world=O.observe(U,V);expected=copy.deepcopy(s['before']);facts=json.loads((H.parent/'inspection.json').read_text())['material_data'];blend=json.loads((H.parent/'material-blend.json').read_text());mat=U.load_asset(blend['parent']);sig,graph=W.graph_proof(N,mat);assert sig==blend['signature'];nodes=list(E.get_material_expressions(mat));count=len(facts['0']['graph']['nodes']);maps={'0':{row['node']:nodes[i].get_path_name() for i,row in enumerate(facts['0']['graph']['nodes'])},'1':blend['source_node_map']};actual={n['node']:n for n in graph['nodes']};checks=[];mi=U.load_asset(blend['material'])
 for key in ['0','1']:
  source=facts[key];assert W.graph_proof(N,U.load_asset(source['parent']))[0]==source['signature'];mapping=maps[key]
  for row in source['graph']['nodes']:
   normalized=json.dumps(row)
   # Replace longest complete node paths first, avoiding name-prefix collisions.
   for old,new in sorted(mapping.items(),key=lambda x:-len(x[0])):normalized=normalized.replace('"'+old+'"','"'+new+'"')
   wanted=json.loads(normalized);target=actual[mapping[row['node']]]
   if 'sampler_source' in wanted['properties']:wanted['properties']['sampler_source']=target['properties']['sampler_source']
   V.C.equal(target,wanted,'Cloned '+key+' '+row['node'])
   a=U.find_object(None,row['node']);b=U.find_object(None,mapping[row['node']])
   if isinstance(a,(U.MaterialExpressionTextureObject,U.MaterialExpressionTextureSample)):
    x=a.get_editor_property('texture');y=b.get_editor_property('texture');assert (x.get_path_name() if x else None)==(y.get_path_name() if y else None)
   if isinstance(a,U.MaterialExpressionTextureSample):assert b.get_editor_property('sampler_source')==U.SamplerSourceMode.SSM_WRAP_WORLD_GROUP_SETTINGS
  for kind in ['scalar','vector','texture']:
   getter=getattr(E,'get_material_instance_'+kind+'_parameter_value')
   for name,value in source[kind].items():V.C.equal(R.encode(getter(mi,name)),value,'Copied contact '+kind+' '+name)
  checks.append(dict(parent=source['parent'],signature=source['signature'],nodes=len(mapping),enumerated_node_properties_and_links_exact=True,texture_pointers_exact=True,sampler_exception='Shared wrap on copied TextureSample nodes only'))
 terrain=expected['actors'][s['actor']]['components'][s['component']];export=json.loads((H/'export-manifest.json').read_text());terrain['mesh']=blend['parent'].rsplit('/',1)[0]+'/'+export['mesh']+'.'+export['mesh'];terrain['materials']=terrain['materials']+[blend['material']];terrain['override_materials']=terrain['override_materials']+[blend['material']]
 water=None
 if s.get('water'):
  w=s['water'];sig0,g0=W.graph_proof(N,U.load_asset(w['parent']));sig1,g1=W.graph_proof(N,U.load_asset(w['candidate_parent']));oldcube='/Game/SeaplaneVR/Islands/Island02/BeachScatter_V1Trial/T_LagoonReflection04.T_LagoonReflection04'
  def norm(g):return json.loads(json.dumps(g).replace(g['material'],'MATERIAL'))
  assert U.find_object(None,w['candidate_parent']+':'+w['cube_node']).get_editor_property('texture').get_path_name()==w['cube'];assert U.find_object(None,w['parent']+':'+w['cube_node']).get_editor_property('texture').get_path_name()==oldcube
  assert norm(g0)==json.loads(json.dumps(norm(g1)).replace(w['cube'],oldcube));params={}
  for kind in ['scalar','vector','texture']:
   pair=[]
   for path in [w['original'],w['candidate']]:
    asset=U.load_asset(path);names=getattr(E,'get_'+kind+'_parameter_names')(asset);getter=getattr(E,'get_material_instance_'+kind+'_parameter_value');pair.append({str(n):R.encode(getter(asset,n)) for n in names})
   V.C.equal(*pair,'Unchanged water '+kind+' parameters');params[kind]=pair[0]
  c=U.find_object(None,w['component']);target=expected['actors'][c.get_owner().get_path_name()]['components'][c.get_path_name()];target['materials']=target['override_materials']=[w['candidate']];water=dict(original_graph=sig0,candidate_graph=sig1,cube_only=True,parameters=params)
 V.C.equal(world,expected,'Full world: one terrain mesh/contact slot and optional cube-only water binding');assert not any(isinstance(a,U.SceneCaptureCube) for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors())
 proof=dict(result='BEACH_FOOT2_SCOPE_VERIFIED',actors=len(world['actors']),contact_graph=sig,original_materials=checks,water=water,scope='All enumerated world fields preserved except owned terrain mesh/fifth contact slot and optional water cube material. Graph proof enumerates known properties; explicit texture pointers and MI parameter readback supplement it. No claim of exhaustive hidden properties.')
 N.write(H/'scope-proof.json',proof);return proof
