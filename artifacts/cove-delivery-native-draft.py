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
  clean()
  if mode=='OPEN':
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
