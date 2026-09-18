"""Inspect and isolate the lagoon water light boundary without changing accepted cliffs."""
from pathlib import Path
import json,gzip,os,runpy,traceback
H=Path(__file__).parent;P=H.with_name('lagoon-beauty-v001');B=Path('D:/SeaplaneVR-Authoring/new-island/art-native');KEY='_island02_lagoon_light1'
def main(N,mode,run_id):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');R=N.module('probe_production_water');observe=lambda:O.observe(U,V);ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);canonical=N.MAP;prior=json.loads((P/'study-manifest.json').read_text());s=getattr(U,KEY,None);content=N.ROOT/'unreal/SeaplaneVR/Content';light=runpy.run_path(str(H.with_name('lagoon-water-v001')/'caustic-study.py'))['light_state']
 def clean():
  assert not level.is_in_play_in_editor() and not U.EditorLoadingAndSavingUtils.get_dirty_content_packages()
  dirty={x.get_path_name() for x in U.EditorLoadingAndSavingUtils.get_dirty_map_packages()};assert dirty<=({s['active_map']} if s and s.get('test') else set()),dirty
 def verify():
  assert s and s['pid']==os.getpid() and ed.get_editor_world().get_outermost().get_path_name()==s['active_map'];V.C.equal(observe(),s['after'],'Current water light world exact');V.C.equal(light(U,s['sun_component']),s['sun_after'],'Sun binding exact');clean()
  if s.get('sun_properties_after'):V.C.equal({k:R.encode(U.find_object(None,s['sun_component']).get_editor_property(k)) for k in s['sun_properties_after']},s['sun_properties_after'],'Inspected sunlight properties exact')
 if mode in ('MOTION_STATUS','MOTION_CANCEL'):
  assert s and s['pid']==os.getpid() and s.get('motion',{}).get('run_id')==run_id
  if mode=='MOTION_CANCEL' and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active'),'Motion callback active'
 out=B/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 try:
  if mode=='OPEN':
   N.clean_world();assert not s;before=observe();V.C.equal(before,json.loads(gzip.decompress((B/'aaa03-continuous69-inspect-1/world-before.json.gz').read_bytes())),'Canonical before light study')
   for k,d in prior['retained_packages'].items():assert N.sha(content/k)==d,k
   assert U.EditorLoadingAndSavingUtils.load_map(prior['map']);after=observe();V.C.equal(after,json.loads(gzip.decompress((P/'study-world.json.gz').read_bytes())),'Saved LagoonBeauty01 exact')
   sun=next(a for a in after['actors'].values() if a['label']=='Sun');sc=next(k for k,c in sun['components'].items() if c['class'].endswith('.DirectionalLightComponent'));sea=next(a for a in after['actors'].values() if a['label']=='GEN_Sea');wc=next(k for k,c in sea['components'].items() if c.get('materials'))
   s=dict(pid=os.getpid(),canonical=before,before=after,after=after,active_map=prior['map'],test=None,sun_component=sc,water_component=wc,sun_before=light(U,sc),sun_after=light(U,sc));setattr(U,KEY,s);verify();(H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(after).encode()));N.write(H/'sun-before.json',s['sun_before']);r.update(result='LAGOON_LIGHT1_CURRENT_MAP_OPENED',map=prior['map'])
  else:
   verify();N.MAP=s['active_map']
   if mode=='INSPECT':
    assert not s['test'];mi=U.find_object(None,s['water_component']).get_material(0);parent=mi.get_editor_property('parent');sig,g=W.graph_proof(N,parent);extras={};unavailable={}
    for k in ('use_hq_forward_reflections','use_planar_forward_reflections','screen_space_reflections','cast_dynamic_shadow_as_masked','translucency_directional_lighting_intensity','translucency_shadow_density_scale','translucency_self_shadow_density_scale','translucency_self_shadow_second_density_scale'):
     try:extras[k]=R.encode(parent.get_editor_property(k))
     except Exception as e:unavailable[k]=str(e)
    props={};sun=U.find_object(None,s['sun_component'])
    for k in ('cast_shadows','cast_translucent_shadows','shadow_bias','shadow_slope_bias','shadow_filter_sharpen','light_source_angle','dynamic_shadow_distance_movable_light','num_dynamic_shadow_cascades','shadow_cascade_bias_distribution','intensity'):
     try:props[k]=R.encode(sun.get_editor_property(k))
     except Exception as e:unavailable['sun_'+k]=str(e)
    params={kind:{str(n):R.encode(getattr(E,'get_material_instance_'+kind+'_parameter_value')(mi,n)) for n in getattr(E,'get_'+kind+'_parameter_names')(mi)} for kind in ('scalar','vector','texture')};reflections={k:a for k,a in s['before']['actors'].items() if 'reflection' in a['label'].lower() or a['label'] in ('SkyLight','Sun')}
    N.write(H/'inspection.json',dict(material=mi.get_path_name(),parent=parent.get_path_name(),signature=sig,graph=g,extra_settings=extras,sun_properties=props,parameters=params,unavailable=unavailable,reflection_actors=reflections));s['sun_properties']=props;s['sun_properties_after']=dict(props);r.update(result='LAGOON_LIGHT1_INSPECTED',material=mi.get_path_name(),extra_settings=extras,sun_properties=props,unavailable=unavailable)
   elif mode in ('NO_SHADOWS','NO_LIGHT_FUNCTION'):
    assert not s['test'];sun=U.find_object(None,s['sun_component']);s['sun_properties_after']=dict(s['sun_properties']);s['test']=mode;sun.modify()
    if mode=='NO_SHADOWS':
     assert sun.get_editor_property('cast_shadows') is True;sun.set_cast_shadows(False);s['sun_properties_after']['cast_shadows']=False
    else:sun.set_light_function_material(None);s['sun_after']=dict(s['sun_before'],material=None)
    V.C.equal(observe(),s['before'],'Isolation changes only separately observed sunlight field');verify();r.update(result='LAGOON_LIGHT1_ISOLATION_APPLIED',test=mode,sun_properties=s['sun_properties_after'],sun_binding=s['sun_after'])
   elif mode=='RESET':
    assert s['test'];assert U.EditorLoadingAndSavingUtils.load_map(prior['map']);s.update(after=s['before'],test=None,sun_after=s['sun_before'],sun_properties_after=dict(s['sun_properties']));verify();r.update(result='LAGOON_LIGHT1_BASELINE_RESTORED')
   elif mode in ('PREPARE','APPLY','SAVE','REOPEN','RESTORE'):
    helper=H/'water-study.py';(out/'executed-study.py').write_bytes(helper.read_bytes());r.update(runpy.run_path(str(helper))['main'](N,s,mode,out,prior))
   elif mode in ('INSPECT_SAND','PREPARE_SAND','APPLY_SAND','REFINE_SAND'):
    helper=H/'beach-study.py';(out/'executed-study.py').write_bytes(helper.read_bytes());r.update(runpy.run_path(str(helper))['main'](N,s,mode,out))
   elif mode=='MOTION_START':
    helper=H/'motion.py';(out/'executed-motion.py').write_bytes(helper.read_bytes());return runpy.run_path(str(helper))['start'](N,s,out,run_id,observe)
   elif mode.startswith('VIEW_'):
    assert U.AutomationLibrary.get_editor_active_viewport_view_mode()==U.ViewModeIndex.VMI_LIT
    if mode=='VIEW_HOME':r.update(W.home_view(N,out))
    else:
     p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());views=json.loads((N.ROOT/'scripts/game/new_island_art_views.json').read_text())['views'];views.update(json.loads((H.with_name('cliff-cage-v063')/'native-config.json').read_text())['camera_overrides']);views.update(dict(canopy_detail=dict(position=[77,196,72],target=[65,224,48]),beach_detail=dict(position=[12,234,1.8],target=[-5,243,1])));p['review_cameras_local_m']=views;name=dict(VIEW_BEACH='beach_to_water',VIEW_ARCH='arch_passage',VIEW_OVERHEAD='lagoon_overhead',VIEW_CANOPY='canopy_detail',VIEW_SAND='beach_detail')[mode];r.update(N.capture_view(p,out,name));r['view_definition']=views[name];r['test']=s['test']
   elif mode=='CLOSE':
    assert not s['test'];assert U.EditorLoadingAndSavingUtils.load_map(canonical);N.MAP=canonical;clean();V.C.equal(observe(),s['canonical'],'Canonical after light study');setattr(U,KEY,None);r.update(result='LAGOON_LIGHT1_CANONICAL_RESTORED')
   else:raise ValueError(mode)
  N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
 finally:N.MAP=canonical
