"""Promote the reviewed complete cove scene to the production map, with explicit rollback."""
from pathlib import Path
import json,gzip,os,traceback
H=Path('C:/Users/User/Desktop/seaplane-vr-game/artifacts/islands/island_02/playable-delivery-v001');P=H.with_name('cove-integration-v001');B=Path('D:/SeaplaneVR-Authoring/new-island/art-native');KEY='_island02_cove_delivery1'
def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');observe=lambda:O.observe(U,V);ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);content=N.ROOT/'unreal/SeaplaneVR/Content';cfg=json.loads((H/'promotion-inputs.json').read_text());prior=cfg['accepted_map'];s=getattr(U,KEY,None);out=B/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 def clean():assert not level.is_in_play_in_editor() and not U.EditorLoadingAndSavingUtils.get_dirty_content_packages() and not U.EditorLoadingAndSavingUtils.get_dirty_map_packages()
 def normalize(w):return json.loads(json.dumps(w).replace(N.MAP,prior['map']).replace('.L_IslandJourney_V1:','.L_Island02CoveIntegration01:'))
 def surface_fields():
  sub=U.get_editor_subsystem(U.EditorActorSubsystem);R=N.module('probe_production_water');E=U.MaterialEditingLibrary;F=N.module('place_foliage_rollout');result=dict(lights={},canopy={})
  for a in sub.get_all_level_actors():
   if a.get_actor_label().startswith('Island02_Canopy_'):
    c=F.live_hism(a);result['canopy'][a.get_actor_label()]=dict(custom=list(c.get_editor_property('per_instance_sm_custom_data')),floats=c.get_editor_property('num_custom_data_floats'),lod=c.get_lod_distance_scale(),velocity=c.get_editor_property('world_position_offset_writes_velocity'),count=c.get_instance_count())
   for c in a.get_components_by_class(U.LightComponentBase):
    row={}
    for k in ['intensity','light_color','temperature','use_temperature','cast_shadows','indirect_lighting_intensity','volumetric_scattering_intensity','intensity_units','use_inverse_squared_falloff','light_falloff_exponent','attenuation_radius','specular_scale','affect_translucent_lighting','light_function_material','light_function_scale','light_function_fade_distance']:
     try:row[k]=R.encode(c.get_editor_property(k))
     except Exception:pass
    result['lights'][a.get_actor_label()+'/'+c.get_name()]=row
  shore=json.loads((P/'shore-proof.json').read_text());mi=U.load_asset(shore['material']);result['beach']={str(n):E.get_material_instance_scalar_parameter_value(mi,n) for n in E.get_scalar_parameter_names(mi)};return result
 try:
  if mode not in ('REFLECTION_STATUS','SAVE_REFLECTION'):clean()
  if mode in ('INSPECT_REFLECTION','OPEN_SAVED_REFLECTION'):
   N.clean_world();assert not s;manifest=json.loads((H/'production-manifest.json').read_text());expected_sha=manifest['map_sha256'] if mode=='INSPECT_REFLECTION' else json.loads((H/'reflection-saved-candidate.json').read_text())['files']['L_IslandJourney_V1.umap']['sha256'];assert N.sha(N.ROOT/cfg['canonical'])==expected_sha;expected=json.loads(gzip.decompress((H/'production-world.json.gz').read_bytes()));V.C.equal(observe(),expected,'Current production authored scene exact');fields=surface_fields();V.C.equal(fields,json.loads((H/'surface-fields.json').read_text()),'Current surface settings exact');sub=U.get_editor_subsystem(U.EditorActorSubsystem);actors=[a for a in sub.get_all_level_actors() if a.get_actor_label()=='Island02_LagoonReflection'];assert len(actors)==1;c=actors[0].get_component_by_class(U.SphereReflectionCaptureComponent);props={}
   for k in ['reflection_source_type','cubemap','brightness','capture_offset','influence_radius','map_build_data_id']:
    try:props[k]=N.module('probe_production_water').encode(c.get_editor_property(k))
    except Exception as e:props[k]=str(e)
   s=dict(pid=os.getpid(),after=expected,fields=fields,promoted=True,reflection_inspected=True);setattr(U,KEY,s);r.update(result='COVE_REFLECTION_INSPECTED',actor=actors[0].get_path_name(),properties=props,build_data_exists=U.EditorAssetLibrary.does_asset_exist('/Game/SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData'));N.write(H/'reflection-inspection.json',r)
   if mode=='OPEN_SAVED_REFLECTION':
    data=N.MAP+'_BuiltData';candidate=json.loads((H/'reflection-saved-candidate.json').read_text());assert N.sha(content/(data[6:]+'.uasset'))==candidate['files']['L_IslandJourney_V1_BuiltData.uasset']['sha256'];assert r['build_data_exists'];record=dict(result='COVE_REFLECTION_FRESH_EDITOR_REOPEN_VERIFIED',map=N.MAP,map_sha256=expected_sha,built_data=data,built_data_sha256=N.sha(content/(data[6:]+'.uasset')),actors=584,canopy_instances=1162,authored_world_and_surface_fields_exact=True,prior_promotion_map_sha256=manifest['map_sha256'],whole_goal_accepted=False);N.write(H/'reflection-manifest.json',record);r.update(record)
  elif mode=='REFLECTION_STATUS':
   assert s and s.get('reflection_inspected');V.C.equal(observe(),s['after'],'Reflection build preserves every actor/component');V.C.equal(surface_fields(),s['fields'],'Reflection build preserves light/material/HISM fields');dirty_content=U.EditorLoadingAndSavingUtils.get_dirty_content_packages();dirty_maps=U.EditorLoadingAndSavingUtils.get_dirty_map_packages();r.update(result='COVE_REFLECTION_STATUS',dirty_content=[x.get_path_name() for x in dirty_content],dirty_maps=[x.get_path_name() for x in dirty_maps],loaded_build_data=str(U.find_object(None,'/Game/SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.L_IslandJourney_V1_BuiltData')),build_data_exists=U.EditorAssetLibrary.does_asset_exist('/Game/SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData'))
  elif mode=='SAVE_REFLECTION':
   assert s and s.get('reflection_inspected');V.C.equal(observe(),s['after'],'Every authored actor/component exact before reflection save');V.C.equal(surface_fields(),s['fields'],'Extra surface values exact before reflection save');data=N.MAP+'_BuiltData';dirty=U.EditorLoadingAndSavingUtils.get_dirty_map_packages()+U.EditorLoadingAndSavingUtils.get_dirty_content_packages();assert {x.get_path_name() for x in dirty}=={N.MAP,data};assert U.EditorLoadingAndSavingUtils.save_packages(dirty,False)
   # Do not reload while Python holds package wrappers. Verify in a fresh editor.
   rows={name:dict(sha256=N.sha(content/'SeaplaneVR/Maps'/name),bytes=(content/'SeaplaneVR/Maps'/name).stat().st_size) for name in ['L_IslandJourney_V1.umap','L_IslandJourney_V1_BuiltData.uasset']};N.write(H/'reflection-saved-candidate.json',dict(result='SAVED_FILES_REOPEN_PENDING',files=rows));r.update(result='COVE_REFLECTION_SAVED_FRESH_REOPEN_REQUIRED',files=rows)
  elif mode=='OPEN':
   N.clean_world();assert not s;assert N.sha(N.ROOT/cfg['canonical'])==cfg['canonical_before_sha256'];before=observe();(H/'production-before.json.gz').write_bytes(gzip.compress(json.dumps(before).encode()))
   for p,d in prior['retained_packages'].items():assert N.sha(content/p)==d,p
   assert U.EditorLoadingAndSavingUtils.load_map(prior['map']);expected=json.loads(gzip.decompress((P/'study-world.json.gz').read_bytes()));V.C.equal(observe(),expected,'Exact reviewed CoveIntegration01 loaded');fields=surface_fields();s=dict(pid=os.getpid(),before=before,expected=expected,fields=fields,promoted=False);setattr(U,KEY,s);N.write(H/'surface-fields.json',fields);r.update(result='COVE_DELIVERY_REVIEWED_SCENE_INSPECTED',actors=len(expected['actors']),canopy_count=sum(v['count'] for v in fields['canopy'].values()))
  elif mode=='PROMOTE':
   assert s and s['pid']==os.getpid() and not s['promoted'];assert ed.get_editor_world().get_outermost().get_path_name()==prior['map'];V.C.equal(observe(),s['expected'],'Reviewed scene before promotion');V.C.equal(surface_fields(),s['fields'],'Reviewed material/light/HISM values before promotion');assert N.sha(N.ROOT/cfg['canonical'])==cfg['canonical_before_sha256'];assert N.sha(Path(cfg['rollback']))==cfg['canonical_before_sha256'];assert U.EditorLoadingAndSavingUtils.save_map(ed.get_editor_world(),N.MAP);assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);actual=observe();V.C.equal(normalize(actual),s['expected'],'Production save/reopen exactly matches reviewed scene');V.C.equal(surface_fields(),s['fields'],'Saved production material/light/HISM values exact');clean();s['promoted']=True;s['after']=actual;(H/'production-world.json.gz').write_bytes(gzip.compress(json.dumps(actual).encode()));record=dict(result='COVE_DELIVERY_PRODUCTION_SAVED_REOPENED',map=N.MAP,map_sha256=N.sha(N.ROOT/cfg['canonical']),prior_map_sha256=cfg['canonical_before_sha256'],reviewed_map=prior['map'],reviewed_map_sha256=prior['map_sha256'],source_sha256=prior['source_sha256'],actors=len(actual['actors']),canopy_instances=sum(v['count'] for v in s['fields']['canopy'].values()),full_world_exact_after_path_normalization=True,light_beach_hism_settings_exact=True,whole_goal_accepted=False);N.write(H/'production-manifest.json',record);r.update(record)
  elif mode=='CHECK':
   assert s and s['promoted'];N.clean_world();V.C.equal(observe(),s['after'],'Current production exact');V.C.equal(surface_fields(),s['fields'],'Current production extra settings exact');r.update(result='COVE_DELIVERY_PRODUCTION_CHECKED',map_sha256=N.sha(N.ROOT/cfg['canonical']))
  elif mode=='CLOSE':
   assert s and s['promoted'];N.clean_world();V.C.equal(observe(),s['after'],'Clean production retained before closing');setattr(U,KEY,None);r.update(result='COVE_DELIVERY_SESSION_CLOSED')
  else:raise ValueError(mode)
  N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
