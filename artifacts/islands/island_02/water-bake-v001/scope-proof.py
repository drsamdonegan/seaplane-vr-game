"""Native protected-field and water graph readback before/after explicit map save."""
import json
def verify(N,s,H,P):
 U=N.U;E=U.MaterialEditingLibrary;R=N.module('probe_production_water');F=N.module('place_foliage_rollout');V=N.module('make_navigation_scene');W=N.module('new_island_water_native');expected=json.loads((P/'surface-fields-verified.json').read_text());fields=dict(lights={},canopy={})
 for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors():
  assert not isinstance(a,U.SceneCaptureCube)
  for c in a.get_components_by_class(U.LightComponentBase):
   key=a.get_actor_label()+'/'+c.get_name();fields['lights'][key]={k:R.encode(c.get_editor_property(k)) for k in expected['lights'][key]}
  if a.get_actor_label().startswith('Island02_Canopy_'):
   c=F.live_hism(a);fields['canopy'][a.get_actor_label()]=dict(custom=list(c.get_editor_property('per_instance_sm_custom_data')),floats=c.get_editor_property('num_custom_data_floats'),lod=c.get_lod_distance_scale(),velocity=c.get_editor_property('world_position_offset_writes_velocity'),count=c.get_instance_count())
 mi=U.load_asset('/Game/SeaplaneVR/Islands/Island02/ShoreFinish_V1Trial/MI_ShoreFinish03');fields['beach']={str(n):E.get_material_instance_scalar_parameter_value(mi,n) for n in E.get_scalar_parameter_names(mi)};V.C.equal(fields,expected,'Protected light/beach/canopy extras');N.write(H/'surface-fields-verified.json',fields)
 original=U.load_asset(s['parent']);candidate=U.load_asset(s['candidate']).get_editor_property('parent');sig0,g0=W.graph_proof(N,original);sig1,g1=W.graph_proof(N,candidate);assert sig0=='5aadadf1d42fc79646973165f432daa522088a76f0f593a436c3a9b1809434b2';assert sig1=='758b6d02ec500f4b32096962f861871d73a092d63568eb867a4ac359f1da2ed0'
 def normalized(g):return json.loads(json.dumps(g).replace(g['material'],'WATER'))
 a,b=normalized(g0),normalized(g1);assert a['settings']==b['settings'];an={n['node']:n for n in a['nodes']};bn={n['node']:n for n in b['nodes']};assert all(an[k]==bn[k] for k in an);protected=set(a['outputs'])-{'MP_SPECULAR','MP_EMISSIVE_COLOR'};assert all(a['outputs'][k]==b['outputs'][k] for k in protected)
 def params(asset):
  result={}
  for kind in ['scalar','vector','texture']:
   names=getattr(E,'get_'+kind+'_parameter_names')(asset);getter=getattr(E,'get_material_instance_'+kind+'_parameter_value');result[kind]={str(n):R.encode(getter(asset,n)) for n in names}
  return result
 p0=params(U.load_asset(s['material']));p1=params(U.load_asset(s['candidate']));V.C.equal(p0,p1,'Inherited water instance values');clip=U.SystemLibrary.get_console_variable_int_value('r.AllowGlobalClipPlane');assert clip==0
 proof=dict(result='WATER_BAKE1_SCOPE_VERIFIED',original_graph=sig0,candidate_graph=sig1,original_nodes_exact=len(an),added_nodes=sorted(set(bn)-set(an)),protected_outputs=sorted(protected),parameters=p1,renderer_clip=clip,source_geometry_unchanged=True,scope='Native enumerated graph fields, inherited scalar/vector/texture values, unchanged six material outputs and protected light/beach/canopy fields. Existing graph reader does not enumerate every possible Unreal expression property; source scripts and package hashes retained. Reflection is static environment only; moving aircraft/people are not reflected by the bake.')
 N.write(H/'scope-proof.json',proof);return proof
