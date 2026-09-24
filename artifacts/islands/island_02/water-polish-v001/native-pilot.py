"""Current-scene water inspection and review through serial official Unreal MCP."""
from pathlib import Path
import json,gzip,os,traceback,copy,runpy
H=Path(__file__).parent;P=H.with_name('playable-delivery-v001');B=Path('D:/SeaplaneVR-Authoring/new-island/art-native');KEY='_island02_water_polish1'

def main(N,mode,run_id):
 U=N.U;E=U.MaterialEditingLibrary;R=N.module('probe_production_water');W=N.module('new_island_water_native');V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');observe=lambda:O.observe(U,V);ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);s=getattr(U,KEY,None);cfg=json.loads((P/'reflection-manifest.json').read_text());content=N.ROOT/'unreal/SeaplaneVR/Content'
 def lightfields():
  fields={};expected=json.loads((P/'surface-fields.json').read_text())['lights']
  for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors():
   for c in a.get_components_by_class(U.LightComponentBase):
    key=a.get_actor_label()+'/'+c.get_name();fields[key]={k:R.encode(c.get_editor_property(k)) for k in expected[key]}
  V.C.equal(fields,expected,'Every accepted light, caustic and shadow field');return fields
 def clean():
  assert not level.is_in_play_in_editor() and not U.EditorLoadingAndSavingUtils.get_dirty_content_packages()
  maps={x.get_path_name() for x in U.EditorLoadingAndSavingUtils.get_dirty_map_packages()};assert maps<=({N.MAP} if s and s.get('applied') else set()),maps
 def verify():
  assert s and s['pid']==os.getpid();assert ed.get_editor_world().get_outermost().get_path_name()==N.MAP;V.C.equal(observe(),s['after'],'Exact current reviewed world');lightfields();clean()
 def surfacefields():
  fields=dict(lights=lightfields(),canopy={});F=N.module('place_foliage_rollout')
  for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors():
   if a.get_actor_label().startswith('Island02_Canopy_'):
    c=F.live_hism(a);fields['canopy'][a.get_actor_label()]=dict(custom=list(c.get_editor_property('per_instance_sm_custom_data')),floats=c.get_editor_property('num_custom_data_floats'),lod=c.get_lod_distance_scale(),velocity=c.get_editor_property('world_position_offset_writes_velocity'),count=c.get_instance_count())
  shore=json.loads((H.with_name('cove-integration-v001')/'shore-proof.json').read_text());mi=U.load_asset(shore['material']);fields['beach']={str(n):E.get_material_instance_scalar_parameter_value(mi,n) for n in E.get_scalar_parameter_names(mi)};V.C.equal(fields,json.loads((P/'surface-fields.json').read_text()),'All accepted light/beach/HISM custom-data/LOD/velocity fields');return fields
 if mode in ('PERF_STATUS','PERF_CANCEL','MOTION_STATUS','MOTION_CANCEL'):
  assert s and s.get('motion',{}).get('run_id')==run_id
  if mode.endswith('CANCEL') and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active'),'Native review callback remains active'
 out=B/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 try:
  if mode=='OPEN_SAVED':
   N.clean_world();assert not s;record=json.loads((H/'saved-candidate.json').read_text());inspection=json.loads((H/'inspection.json').read_text());proof=json.loads((H/'material-ripples-proof.json').read_text());world=observe();expected=json.loads(gzip.decompress((H/'world-ripples-after.json.gz').read_bytes()));V.C.equal(world,expected,'Fresh reopened complete reviewed world');assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==record['map_sha256'];assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==record['built_data_sha256'];assert record['built_data_sha256']==cfg['built_data_sha256']
   for p,d in proof['packages'].items():assert N.sha(content/p)==d,p
   parent=U.load_asset(proof['parent']);assert W.graph_proof(N,parent)[0]==proof['signature'];mi=U.load_asset(proof['material']);params={kind:{str(n):R.encode(getattr(E,'get_material_instance_'+kind+'_parameter_value')(mi,n)) for n in getattr(E,'get_'+kind+'_parameter_names')(mi)} for kind in ('scalar','vector','texture')};V.C.equal(params,inspection['parameters'],'Fresh saved parameter values');V.C.equal({k:R.encode(parent.get_editor_property(k)) for k in inspection['extra_settings']},inspection['extra_settings'],'Fresh reflection settings exact')
   s=dict(pid=os.getpid(),before=json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes())),after=world,applied=True,saved=True,proof_name='material-ripples-proof.json',water_component=inspection['water_component'],source_material=inspection['material'],source_parent=inspection['parent'],source_signature=inspection['signature'],source_graph=inspection['graph'],parameters=inspection['parameters'],extra_settings=inspection['extra_settings'],original_camera=ed.get_level_viewport_camera_info(),original_game_view=level.editor_get_game_view());setattr(U,KEY,s);verify();r.update(record,result='WATER_POLISH1_FRESH_EDITOR_REOPEN_VERIFIED',mode=mode,pid=os.getpid(),save_pid=record['pid'],actors=len(world['actors']),fresh_pid=os.getpid(),built_data=N.MAP+'_BuiltData');N.write(H/'saved-manifest.json',r)
  elif mode=='INSPECT':
   N.clean_world();assert not s;assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==cfg['map_sha256'];assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==cfg['built_data_sha256'];world=observe();V.C.equal(world,json.loads(gzip.decompress((P/'production-world.json.gz').read_bytes())),'Current packaged authored scene exact')
   sea=next(a for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors() if a.get_actor_label()=='GEN_Sea');c=sea.static_mesh_component;mi=c.get_material(0);parent=mi.get_editor_property('parent');signature,graph=W.graph_proof(N,parent);previous=json.loads((H.with_name('lagoon-light-v001')/'material-proof.json').read_text());assert signature==previous['signature'];params={kind:{str(n):R.encode(getattr(E,'get_material_instance_'+kind+'_parameter_value')(mi,n)) for n in getattr(E,'get_'+kind+'_parameter_names')(mi)} for kind in ('scalar','vector','texture')};V.C.equal(params,previous['parameters'],'Current inherited water parameters exact');extras={k:R.encode(parent.get_editor_property(k)) for k in ['use_hq_forward_reflections','use_planar_forward_reflections','screen_space_reflections','translucency_directional_lighting_intensity']}
   s=dict(pid=os.getpid(),before=world,after=world,applied=False,water_component=c.get_path_name(),source_material=mi.get_path_name(),source_parent=parent.get_path_name(),source_signature=signature,source_graph=graph,parameters=params,extra_settings=extras,original_camera=ed.get_level_viewport_camera_info(),original_game_view=level.editor_get_game_view());setattr(U,KEY,s);verify();(H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(world).encode()));N.write(H/'inspection.json',dict(material=s['source_material'],parent=s['source_parent'],signature=signature,graph=graph,parameters=params,extra_settings=extras,water_component=s['water_component'],world_map=cfg,light_fields=lightfields(),cvars={k:U.SystemLibrary.get_console_variable_string_value(k) for k in ['r.ForwardShading','r.MSAACount','r.ReflectionEnvironment','r.RefractionQuality']}));r.update(result='WATER_POLISH1_CURRENT_INSPECTION_PASS',actors=len(world['actors']),material=s['source_material'],signature=signature)
  else:
   verify()
   if mode.startswith('VIEW_'):
    if mode=='VIEW_HOME':r.update(W.home_view(N,out))
    else:
     p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());views=json.loads((N.ROOT/'scripts/game/new_island_art_views.json').read_text())['views'];views.update(json.loads((H.with_name('cliff-cage-v063')/'native-config.json').read_text())['camera_overrides']);views['camp_arrival']=dict(position=[-9,215,2.8],target=[9,236,4]);p['review_cameras_local_m']=views;name={'VIEW_ARCH':'arch_passage','VIEW_BEACH':'beach_to_water','VIEW_OVERHEAD':'lagoon_overhead','VIEW_OFFSHORE':'offshore_approach','VIEW_CAMP':'camp_arrival'}[mode];r.update(N.capture_view(p,out,name));r['view_definition']=views[name]
    r['applied']=s['applied']
   elif mode in ('PERF_START','MOTION_START'):
    helper=H/('perf.py' if mode=='PERF_START' else 'lightweight-motion.py');(out/('executed-'+helper.name)).write_bytes(helper.read_bytes());return runpy.run_path(str(helper))['start'](N,s,out,run_id,observe)
   elif mode in ('SELECT_BASELINE','SELECT_RETAINED'):
    assert not s.get('saved');target=s['source_material'] if mode=='SELECT_BASELINE' else json.loads((H/'material-ripples-proof.json').read_text())['material'];c=U.find_object(None,s['water_component']);c.modify();c.set_material(0,U.load_asset(target));expected=copy.deepcopy(s['before']);row=expected['actors'][c.get_owner().get_path_name()]['components'][s['water_component']];row['materials']=[target];row['override_materials']=[target];s.update(after=expected,applied=True);verify();r.update(result='WATER_POLISH1_REVIEW_BINDING_SELECTED',material=target)
   elif mode=='VERIFY_SURFACES':
    fields=surfacefields();N.write(H/'surface-fields-verified.json',fields);r.update(result='WATER_POLISH1_ALL_SURFACES_EXACT',canopy_instances=sum(v['count'] for v in fields['canopy'].values()),canopy_groups=len(fields['canopy']))
   elif mode=='SAVE':
    assert s['applied'] and not s.get('saved');proof=json.loads((H/'material-ripples-proof.json').read_text());assert U.find_object(None,s['water_component']).get_material(0).get_path_name()==proof['material'];assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==cfg['map_sha256'];assert N.sha(H/'JourneyBeforeWaterPolish.umap.rollback')==cfg['map_sha256'];assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==cfg['built_data_sha256'];assert {x.get_path_name() for x in U.EditorLoadingAndSavingUtils.get_dirty_map_packages()}=={N.MAP};assert level.save_current_level();N.clean_world();verify();assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==cfg['built_data_sha256'];s['saved']=True;r.update(result='WATER_POLISH1_SAVED_FRESH_REOPEN_REQUIRED',map=N.MAP,map_sha256=N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap'),built_data_sha256=cfg['built_data_sha256'],prior_map_sha256=cfg['map_sha256'],material=proof['material'],one_water_binding_changed=True);N.write(H/'saved-candidate.json',r)
   elif mode=='CLOSE':
    assert not s['applied'] or s.get('saved');N.clean_world();ed.set_level_viewport_camera_info(*s['original_camera']);level.editor_set_game_view(s['original_game_view']);setattr(U,KEY,None);r.update(result='WATER_POLISH1_SESSION_CLOSED')
   else:
    helper=H/'material-study.py';(out/'executed-study.py').write_bytes(helper.read_bytes());r.update(runpy.run_path(str(helper))['main'](N,s,mode,out));verify()
  N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
