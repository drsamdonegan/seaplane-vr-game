"""Connect the wooded rim and integrate local cove illumination, preserving the home scene."""
from pathlib import Path
import json,gzip,os,traceback,copy,math,runpy
H=Path(__file__).parent;P=H.with_name('arrival-camp-v001');B=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
DEST='/Game/SeaplaneVR/Islands/Island02/CoveIntegration_V1Trial';MAP=DEST+'/L_Island02CoveIntegration01';KEY='_island02_cove_integration1';PREFIX='Island02_CoveFill_'
def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');F=N.module('place_foliage_rollout');R=N.module('probe_production_water');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);sub=U.get_editor_subsystem(U.EditorActorSubsystem);observe=lambda:O.observe(U,V);prior=json.loads((P/'study-manifest.json').read_text());s=getattr(U,KEY,None);canonical=N.MAP;content=N.ROOT/'unreal/SeaplaneVR/Content';config=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text())
 if mode in ('MOTION_STATUS','PERF_STATUS','MOTION_CANCEL'):
  assert s and s.get('motion',{}).get('run_id')==run_id
  if mode=='MOTION_CANCEL' and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active'),'Review callback active'
 out=B/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 def clean():
  assert not level.is_in_play_in_editor();dirty_content={x.get_path_name() for x in U.EditorLoadingAndSavingUtils.get_dirty_content_packages()};assert dirty_content<=({DEST+'/MI_CoveBeach01'} if mode=='ADD_BEACH' else set()),dirty_content
  dirty={x.get_path_name() for x in U.EditorLoadingAndSavingUtils.get_dirty_map_packages()};assert dirty<=({s['active_map']} if s and s.get('applied') else set()),dirty
 def verify():
  assert s and s['pid']==os.getpid() and ed.get_editor_world().get_outermost().get_path_name()==s['active_map'];V.C.equal(observe(),s['after'],'Current integrated cove world');clean()
 def normalize(w):return json.loads(json.dumps(w).replace(MAP,prior['map']).replace('.L_Island02CoveIntegration01:','.L_Island02ArrivalCamp01:'))
 def groups():return {F.live_hism(a).static_mesh.get_path_name():F.live_hism(a) for a in sub.get_all_level_actors() if a.get_actor_label().startswith('Island02_Canopy_')}
 def verify_original(w):
  w=normalize(w);w['actors']={k:a for k,a in w['actors'].items() if not a['label'].startswith(PREFIX)}
  for ak,a in w['actors'].items():
   if s.get('beach') and a['label']=='Island02_Continuous69_Diagnostic':
    for ck,c in a['components'].items():
     if 'materials' not in c:continue
     old=s['before']['actors'][ak]['components'][ck];expected=list(old['materials'])
     for slot in [1,3]:expected[slot]=s['beach']['material']
     V.C.equal(c['materials'],expected,'Only two declared beach slots changed');V.C.equal(c['override_materials'],s['beach']['overrides'],'Declared beach overrides exact');c['materials']=old['materials'];c['override_materials']=old['override_materials']
   if not a['label'].startswith('Island02_Canopy_'):continue
   for ck,c in a['components'].items():
    if 'instance_count' not in c:continue
    old=s['before']['actors'][ak]['components'][ck];count=old['instance_count'];V.C.equal(c['instance_local_transforms'][:count],old['instance_local_transforms'],'Every original canopy transform exact')
    for key in ['instance_count','instance_local_transforms','instance_transforms_sha256','instance_custom_data_sha256']:c[key]=old[key]
  V.C.equal(w,s['before'],'Every original actor/component preserved except verified appended instances')
  for mesh,c in groups().items():
   before=s['groups'][mesh];custom=list(c.get_editor_property('per_instance_sm_custom_data'));assert custom[:len(before['custom'])]==before['custom'];assert all(x==0 for x in custom[len(before['custom']):]);assert c.get_editor_property('num_custom_data_floats')==before['floats'];assert c.get_editor_property('world_position_offset_writes_velocity')==before['velocity'];assert c.get_lod_distance_scale()==before['lod']
 def lights():
  result={}
  keys=['intensity','light_color','temperature','use_temperature','cast_shadows','indirect_lighting_intensity','volumetric_scattering_intensity','intensity_units','use_inverse_squared_falloff','attenuation_radius','source_radius','soft_source_radius','specular_scale','affect_translucent_lighting','light_function_material','light_function_scale','light_function_fade_distance']
  for a in sub.get_all_level_actors():
   if a.get_actor_label().startswith(PREFIX):continue
   for c in a.get_components_by_class(U.LightComponentBase):
    row={}
    for key in keys:
     try:row[key]=R.encode(c.get_editor_property(key))
     except Exception:pass
    result[a.get_actor_label()+'/'+c.get_name()]=row
  return result
 def verify_additions():
  light=json.loads((H/'lighting-proof.json').read_text());owned=[a for a in sub.get_all_level_actors() if a.get_actor_label()==light['actor']];assert len(owned)==1;c=owned[0].get_component_by_class(U.PointLightComponent);V.C.equal({k:R.encode(c.get_editor_property(k)) for k in light['settings']},light['settings'],'Local fill settings saved exact');assert N.xyz(owned[0].get_actor_location())==light['position_cm'];shore=json.loads((H/'shore-proof.json').read_text());mi=U.load_asset(shore['material']);assert mi.get_editor_property('parent').get_path_name()==shore['parent'];E=U.MaterialEditingLibrary;V.C.equal({str(n):E.get_material_instance_scalar_parameter_value(mi,n) for n in E.get_scalar_parameter_names(mi)},shore['scalars_after'],'Saved beach values exact')
 try:
  if mode=='OPEN':
   N.clean_world();assert not s;before=observe()
   for k,d in prior['retained_packages'].items():assert N.sha(content/k)==d,k
   assert U.EditorLoadingAndSavingUtils.load_map(prior['map']);after=observe();V.C.equal(after,json.loads(gzip.decompress((P/'study-world.json.gz').read_bytes())),'Saved ArrivalCamp01 exact');s=dict(pid=os.getpid(),canonical=before,before=after,after=after,active_map=prior['map'],applied=False);setattr(U,KEY,s);verify();s['lights_before']=lights();s['groups']={mesh:dict(custom=list(c.get_editor_property('per_instance_sm_custom_data')),floats=c.get_editor_property('num_custom_data_floats'),velocity=c.get_editor_property('world_position_offset_writes_velocity'),lod=c.get_lod_distance_scale(),count=c.get_instance_count()) for mesh,c in groups().items()};r.update(result='COVE_INTEGRATION_PARENT_OPENED',actors=len(after['actors']))
  else:
   verify();N.MAP=s['active_map'];V.C.equal(lights(),s['lights_before'],'Original sun/sky/light settings exact')
   if mode=='INSPECT':
    facts=dict(lights=s['lights_before'],groups=s['groups'],source=json.loads((H/'source-manifest.json').read_text()),render_settings={k:U.SystemLibrary.get_console_variable_int_value(k) for k in ['r.ForwardShading','r.MSAACount','r.ShadowQuality','r.SkyLightingQuality']},light_units=[k for k in dir(U.LightUnits) if k.isupper()],pointlight_api=[n for n in dir(U.PointLightComponent) if n.startswith('set_') and any(k in n for k in ['intensity','light_color','attenuation','specular','shadow','source'])]);N.write(H/'native-inspection.json',facts);r.update(result='COVE_INTEGRATION_INPUTS_INSPECTED',lights=facts['lights'],light_units=facts['light_units'])
   elif mode=='ADD_TREES':
    assert not s['applied'];source=json.loads((H/'source-manifest.json').read_text());assert N.sha(H/'placements.json')==source['placements_sha256'];rows=json.loads((H/'placements.json').read_text())['rows'];by_mesh={}
    for row in rows:by_mesh.setdefault(row['native_prototype'],[]).append(row)
    actual_groups=groups();proof={}
    for mesh,rows in by_mesh.items():
     c=actual_groups[mesh];start=c.get_instance_count();poses=[U.Transform(N.local_world(config,row['position_m']),U.Rotator(pitch=0,yaw=config['world_transform']['yaw_deg']+row['yaw_deg'],roll=0),U.Vector(*row['scale'])) for row in rows];ids=c.add_instances(poses,True,True,False);assert list(ids)==list(range(start,start+len(rows)));assert c.get_instance_count()==start+len(rows)
     proof[mesh]=dict(original_count=start,added=len(rows),errors=N.module('place_groundcover').verify_generated_poses([F.observed_pose(c.get_instance_transform(i,True)) for i in ids],[F.observed_pose(t) for t in poses]))
    after=observe();s.update(applied=True,after=after);verify_original(after);N.write(H/'native-placement-proof.json',proof);r.update(result='COVE_INTEGRATION_TREES_APPENDED',added=sum(v['added'] for v in proof.values()),groups=len(proof))
   elif mode=='ADD_BEACH':
    assert s['applied'] and not s.get('beach');E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');a=next(a for a in sub.get_all_level_actors() if a.get_actor_label()=='Island02_Continuous69_Diagnostic');c=a.get_component_by_class(U.StaticMeshComponent);mi=c.get_material(1);assert c.get_material(3)==mi;old=json.loads((H.with_name('lagoon-light-v001')/'sand-proof.json').read_text());assert mi.get_path_name()==old['material'];assert W.graph_proof(N,mi.get_editor_property('parent'))[0]==old['signature'];cfg=json.loads((H/'shore-config.json').read_text());names=E.get_scalar_parameter_names(mi);before={str(n):E.get_material_instance_scalar_parameter_value(mi,n) for n in names};V.C.equal(before,old['parameters']['scalar'],'Current beach parameters inspected');target=U.load_asset(DEST+'/MI_CoveBeach01') if U.EditorAssetLibrary.does_asset_exist(DEST+'/MI_CoveBeach01') else U.EditorAssetLibrary.duplicate_asset(mi.get_path_name(),DEST+'/MI_CoveBeach01');assert target and target.get_editor_property('parent')==mi.get_editor_property('parent')
    for k,v in cfg['scalars'].items():
     assert k in before;E.set_material_instance_scalar_parameter_value(target,k,v) # UE5.8 returns false unconditionally; validate native readback below.
    E.update_material_instance(target);actual={str(n):E.get_material_instance_scalar_parameter_value(target,n) for n in names};expected=dict(before,**cfg['scalars']);assert all(abs(actual[k]-v)<1e-6 for k,v in expected.items());assert U.EditorAssetLibrary.save_loaded_asset(target,False);c.modify()
    for slot in [1,3]:c.set_material(slot,target)
    s['beach']=dict(material=target.get_path_name(),overrides=[R.encode(m) for m in c.get_editor_property('override_materials')]);s['after']=observe();verify_original(s['after']);N.write(H/'shore-proof.json',dict(config=cfg,source_material=mi.get_path_name(),material=target.get_path_name(),parent=target.get_editor_property('parent').get_path_name(),scalars_before=before,scalars_after=actual,master_signature=old['signature'],original_scalar_parameters_exact=True,new_texture_samples=0));r.update(result='COVE_INTEGRATION_SHORE_BLEND_APPLIED')
   elif mode in ('ADD_FILL','TUNE_FILL'):
    assert s['applied'];cfg=json.loads((H/'lighting-config.json').read_text());owned=[a for a in sub.get_all_level_actors() if a.get_actor_label().startswith(PREFIX)]
    if mode=='ADD_FILL':
     assert not owned;a=sub.spawn_actor_from_class(U.PointLight,N.local_world(config,cfg['position_m']));assert a;a.set_actor_label(PREFIX+'BeachBounce');owned=[a]
    assert len(owned)==1;a=owned[0];c=a.get_component_by_class(U.PointLightComponent);c.set_mobility(U.ComponentMobility.MOVABLE);c.set_editor_property('use_inverse_squared_falloff',False,U.PropertyAccessChangeNotifyMode.NEVER);c.set_intensity_units(U.LightUnits.UNITLESS);c.set_light_falloff_exponent(cfg.get('falloff_exponent',8.0));c.set_light_color(U.LinearColor(*cfg['linear_colour']),False);c.set_attenuation_radius(cfg['radius_m']*100);c.set_cast_shadows(False);c.set_specular_scale(0);c.set_source_radius(1000);c.set_volumetric_scattering_intensity(0);c.set_indirect_lighting_intensity(0);c.set_intensity(cfg['intensity']);s['after']=observe();verify_original(s['after']);N.write(H/'lighting-proof.json',dict(config=cfg,actor=a.get_actor_label(),component=c.get_path_name(),position_cm=N.xyz(a.get_actor_location()),settings={k:R.encode(c.get_editor_property(k)) for k in ['intensity','light_color','intensity_units','use_inverse_squared_falloff','light_falloff_exponent','cast_shadows','attenuation_radius','specular_scale','volumetric_scattering_intensity','indirect_lighting_intensity','affect_translucent_lighting']}));r.update(result='COVE_INTEGRATION_LOCAL_FILL_APPLIED',config=cfg)
   elif mode.startswith('VIEW_'):
    views=json.loads((N.ROOT/'scripts/game/new_island_art_views.json').read_text())['views'];views.update(json.loads((H.with_name('cliff-cage-v063')/'native-config.json').read_text())['camera_overrides']);views.update(camp_arrival=dict(position=[-9,215,2.8],target=[9,236,4]),camp_close=dict(position=[10,228,3.2],target=[14,234,2.7]),canopy_detail=dict(position=[77,196,72],target=[65,224,48]));name={'VIEW_WHOLE':'whole_island','VIEW_ARRIVAL':'camp_arrival','VIEW_CAMP':'camp_close','VIEW_CANOPY':'canopy_detail','VIEW_ARCH':'arch_passage','VIEW_BEACH':'beach_to_water','VIEW_OVERHEAD':'lagoon_overhead'}[mode];config['review_cameras_local_m']=views;r.update(N.capture_view(config,out,name));r['view_definition']=views[name]
   elif mode=='SAVE':
    assert s['applied'] and not U.EditorAssetLibrary.does_asset_exist(MAP);assert json.loads((H/'visual-review.json').read_text())['decision']=='retain_working_revision';verify_original(observe());assert U.EditorLoadingAndSavingUtils.save_map(ed.get_editor_world(),MAP);assert U.EditorLoadingAndSavingUtils.load_map(MAP);after=observe();V.C.equal(normalize(after),s['after'],'Saved reopened complete integrated cove exact');verify_original(after);s.update(active_map=MAP,after=after);pkgs={p.relative_to(content).as_posix():N.sha(p) for p in (content/DEST[6:]).rglob('*') if p.suffix in ('.umap','.uasset')};record=dict(result='COVE_INTEGRATION_SAVED_REOPENED',map=MAP,map_sha256=pkgs[MAP[6:]+'.umap'],prior_map=prior['map'],retained_packages=pkgs,source_sha256=json.loads((H/'source-manifest.json').read_text())['sha256'],actors=len(after['actors']),added_plants=json.loads((H/'placements.json').read_text())['added'],production_promoted=False,whole_goal_accepted=False);(H/'study-world.json.gz').write_bytes(gzip.compress(json.dumps(after).encode()));N.write(H/'study-manifest.json',record);r.update(record)
    verify_additions()
   elif mode in ('PERF_START','MOTION_START'):
    assert s['active_map']==MAP;verify_additions();helper=H/('perf.py' if mode=='PERF_START' else 'motion.py');(out/('executed-'+helper.name)).write_bytes(helper.read_bytes());return runpy.run_path(str(helper))['start'](N,s,out,run_id,observe)
   elif mode=='RESTORE':
    assert U.EditorLoadingAndSavingUtils.load_map(prior['map']);V.C.equal(observe(),s['before'],'ArrivalCamp01 restored');V.C.equal(lights(),s['lights_before'],'Original lighting restored');s.update(active_map=prior['map'],after=s['before'],applied=False);r.update(result='COVE_INTEGRATION_PARENT_RESTORED')
   elif mode=='CLOSE':
    assert not s['applied'];assert U.EditorLoadingAndSavingUtils.load_map(canonical);N.MAP=canonical;V.C.equal(observe(),s['canonical'],'Canonical restored');clean();setattr(U,KEY,None);r.update(result='COVE_INTEGRATION_SESSION_CLOSED')
   else:raise ValueError(mode)
  N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
 finally:N.MAP=canonical
