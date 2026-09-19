"""Read back the limited leaf and cube changes; preserve all original graph nodes."""
import json
def verify(N,s,H):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');R=N.module('probe_production_water');trial=json.loads((H/'ao-trial.json').read_text());proof={}
 def norm(g):return json.loads(json.dumps(g).replace(g['material'],'MATERIAL'))
 for src,path in trial['materials'].items():
  original=U.load_asset(src);m=U.load_asset(path);sig0,g0=W.graph_proof(N,original);sig1,g1=W.graph_proof(N,m);assert sig0==s['materials'][src]['signature'];assert sig1==trial['proof'][path]['signature'];a,b=norm(g0),norm(g1);assert a['settings']==b['settings'];an={n['node']:n for n in a['nodes']};bn={n['node']:n for n in b['nodes']};assert all(an[k]==bn[k] for k in an);protected=set(a['outputs'])-{'MP_BASE_COLOR'};assert all(a['outputs'][k]==b['outputs'][k] for k in protected);assert len(bn)-len(an)==4
  for k in ('opacity_mask_clip_value','two_sided','shading_model'):V.C.equal(R.encode(m.get_editor_property(k)),s['materials'][src]['extra'][k],'Original leaf '+k)
  mask=E.get_material_property_input_node(m,U.MaterialProperty.MP_OPACITY_MASK);assert mask.get_name()==E.get_material_property_input_node(original,U.MaterialProperty.MP_OPACITY_MASK).get_name();assert E.get_material_property_input_node_output_name(m,U.MaterialProperty.MP_OPACITY_MASK)=='A';lerp=U.find_object(None,path+':MaterialExpressionLinearInterpolate_0');assert abs(lerp.get_editor_property('const_a')-.35)<1e-6 and lerp.get_editor_property('const_b')==1.;assert U.find_object(None,path+':MaterialExpressionTextureSample_0').get_editor_property('texture').get_path_name()==trial['texture']
  proof[path]=dict(original_graph=sig0,candidate_graph=sig1,original_nodes_exact=len(an),added_nodes=sorted(set(bn)-set(an)),protected_outputs=sorted(protected),subsurface_output=R.encode(E.get_material_property_input_node(m,U.MaterialProperty.MP_SUBSURFACE_COLOR)))
 for src,row in s['materials'].items():assert W.graph_proof(N,U.load_asset(src))[0]==row['signature']
 water=None
 if s.get('water'):
  w=s['water'];sig0,g0=W.graph_proof(N,U.load_asset(w['parent']));sig1,g1=W.graph_proof(N,U.load_asset(w['candidate_parent']));a,b=norm(g0),norm(g1);needle=w['cube'];replacement='/Game/SeaplaneVR/Islands/Island02/WaterBake_V1Trial/T_LagoonReflection01.T_LagoonReflection01';assert U.find_object(None,w['candidate_parent']+':'+w['cube_node']).get_editor_property('texture').get_path_name()==needle;assert U.find_object(None,w['parent']+':'+w['cube_node']).get_editor_property('texture').get_path_name()==replacement;b=json.loads(json.dumps(b).replace(needle,replacement));assert a==b,'Only water cube texture may differ'
  params={}
  for kind in ('scalar','vector','texture'):
   values=[]
   for path in (w['original'],w['candidate']):
    asset=U.load_asset(path);names=getattr(E,'get_'+kind+'_parameter_names')(asset);getter=getattr(E,'get_material_instance_'+kind+'_parameter_value');values.append({str(n):R.encode(getter(asset,n)) for n in names})
   V.C.equal(values[0],values[1],'Original water '+kind+' parameters');params[kind]=values[1]
  water=dict(original_graph=sig0,candidate_graph=sig1,cube_only=True,parameters=params)
 assert not any(isinstance(a,U.SceneCaptureCube) for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors());t=U.load_asset(trial['texture']);assert not t.get_editor_property('srgb');r=dict(result='LEAF_SHADE1_SCOPE_VERIFIED',materials=proof,water=water,scope='Enumerated native material graph fields; no claim of exhaustive hidden properties. Four matching mature-tree far materials only; source/mesh/roots/alpha/near leaves preserved. Source-derived low-frequency AO; refreshed static water reflection, no per-frame capture.');N.write(H/'scope-proof.json',r);return r
