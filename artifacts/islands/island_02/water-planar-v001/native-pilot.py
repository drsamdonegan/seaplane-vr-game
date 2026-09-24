"""Bounded planar-water experiment through serial Unreal MCP, original map unsaved."""
from pathlib import Path
import os,json,gzip,copy,traceback,runpy
H=Path(__file__).parent;P=H.with_name('crown-lod-v001');KEY='_island02_water_planar1';DEST='/Game/SeaplaneVR/Islands/Island02/WaterPlanar_V1Trial'
PROPS=['screen_percentage','normal_distortion_strength','prefilter_roughness','prefilter_roughness_distance','extra_fov','distance_from_plane_fadeout_start','distance_from_plane_fadeout_end','angle_from_plane_fade_start','angle_from_plane_fade_end','render_scene_two_sided','show_preview_plane','max_view_distance_override','lod_distance_factor','hidden_actors','show_flag_settings','primitive_render_mode','capture_every_frame','visible']

def main(N,mode,run_id):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');R=N.module('probe_production_water');V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');actors=U.get_editor_subsystem(U.EditorActorSubsystem);ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);content=N.ROOT/'unreal/SeaplaneVR/Content';record=json.loads((P/'saved-manifest.json').read_text());observe=lambda:O.observe(U,V);s=getattr(U,KEY,None)
 def verify():
  assert s and s['pid']==os.getpid() and not level.is_in_play_in_editor();actual=observe();expected=copy.deepcopy(s['before'])
  if s.get('actor'):
   expected['actors'][s['actor']]=s['planar_world']
  if s.get('selected'):
   c=U.find_object(None,s['component']);row=expected['actors'][c.get_owner().get_path_name()]['components'][s['component']];row['materials']=row['override_materials']=[s['candidate']]
  V.C.equal(actual,expected,'Only bounded planar preview');assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==record['map_sha256'];assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==record['built_data_sha256'];assert not U.EditorLoadingAndSavingUtils.get_dirty_content_packages()
 def properties(c):return {k:R.encode(c.get_editor_property(k)) for k in PROPS}
 def select(wanted):
  c=U.find_object(None,s['component']);c.set_material(0,U.load_asset(s['candidate'] if wanted else s['material']))
  if s.get('actor'):
   a=U.find_object(None,s['actor']);p=a.get_component_by_class(U.PlanarReflectionComponent);p.set_visibility(wanted,False);s['planar_world']=observe()['actors'][s['actor']]
  s['selected']=wanted
 if mode in ('PERF_STATUS','PERF_CANCEL'):
  assert s and s.get('motion',{}).get('run_id')==run_id
  if mode=='PERF_CANCEL' and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active')
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 try:
  if mode in ('INSPECT','INSPECT_REOPEN'):
   N.clean_world();assert not s;world=observe();V.C.equal(world,json.loads(gzip.decompress((P/'world-candidate.json.gz').read_bytes())),'Original CrownLOD world');c=U.load_object(None,W.recipe()['component']);mi=c.get_material(0);mat=mi.get_editor_property('parent');sig,graph=W.graph_proof(N,mat)
   s=dict(pid=os.getpid(),before=world,component=c.get_path_name(),material=mi.get_path_name(),parent=mat.get_path_name(),camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),selected=False);setattr(U,KEY,s);verify();defaults=properties(U.get_default_object(U.PlanarReflectionComponent));clip=U.SystemLibrary.get_console_variable_int_value('r.AllowGlobalClipPlane');s['clip']=clip;r.update(result='WATER_PLANAR1_INSPECTED',actors=len(world['actors']),material=s['material'],parent=s['parent'],signature=sig,planar_defaults=defaults,clip_plane=clip,forward=U.SystemLibrary.get_console_variable_int_value('r.ForwardShading'),stereo=U.SystemLibrary.get_console_variable_int_value('vr.InstancedStereo'));N.write(H/(('inspection-reopened' if mode=='INSPECT_REOPEN' else 'inspection-clip'+str(clip))+'.json'),dict(r,graph=graph));(H/(('world-reopened' if mode=='INSPECT_REOPEN' else 'world-clip'+str(clip))+'.json.gz')).write_bytes(gzip.compress(json.dumps(world).encode()))
   if mode=='INSPECT_REOPEN':
    assert clip==0;expected=json.loads((P/'surface-fields-verified.json').read_text());fields=dict(lights={},canopy={});F=N.module('place_foliage_rollout')
    for a in actors.get_all_level_actors():
     for c in a.get_components_by_class(U.LightComponentBase):
      key=a.get_actor_label()+'/'+c.get_name();fields['lights'][key]={k:R.encode(c.get_editor_property(k)) for k in expected['lights'][key]}
     if a.get_actor_label().startswith('Island02_Canopy_'):
      c=F.live_hism(a);fields['canopy'][a.get_actor_label()]=dict(custom=list(c.get_editor_property('per_instance_sm_custom_data')),floats=c.get_editor_property('num_custom_data_floats'),lod=c.get_lod_distance_scale(),velocity=c.get_editor_property('world_position_offset_writes_velocity'),count=c.get_instance_count())
    mi=U.load_asset('/Game/SeaplaneVR/Islands/Island02/ShoreFinish_V1Trial/MI_ShoreFinish03');fields['beach']={str(n):E.get_material_instance_scalar_parameter_value(mi,n) for n in E.get_scalar_parameter_names(mi)};V.C.equal(fields,expected,'All protected extra fields');assert sig=='5aadadf1d42fc79646973165f432daa522088a76f0f593a436c3a9b1809434b2';r.update(result='WATER_PLANAR1_FRESH_RESTORATION_PASS',map_sha256=record['map_sha256'],built_data_sha256=record['built_data_sha256'],actors=584,plants=sum(x['count'] for x in fields['canopy'].values()),production_art_change_retained=False);N.write(H/'restoration.json',r);(H/'world-reopened.json.gz').write_bytes(gzip.compress(json.dumps(world).encode()))
  else:
   if mode=='RECOVER_CREATE':
    assert not s.get('actor');actual=observe();extra=set(actual['actors'])-set(s['before']['actors']);assert len(extra)==1;path=next(iter(extra));a=U.find_object(None,path);assert a.get_actor_label()=='Island02_PlanarReflection_Pilot' and isinstance(a,U.PlanarReflection);c=a.get_component_by_class(U.PlanarReflectionComponent);s['actor']=path;s['planar_component']=c.get_path_name();s['planar_world']=actual['actors'][path];verify();c.set_visibility(False,False);s['planar_world']=observe()['actors'][path];verify();r.update(result='WATER_PLANAR1_PARTIAL_CREATE_RECOVERED_DISABLED',actor=path,component=c.get_path_name(),properties=properties(c),api={k:getattr(c,k).__doc__ for k in dir(c) if 'hidden' in k.lower() or 'show_flag' in k.lower() or 'template' in k.lower()});N.write(out/'result.json',r);return json.dumps(r)
   verify()
   if mode=='VIEW_HOME':r.update(W.home_view(N,out))
   elif mode.startswith('VIEW_'):
    p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());views=json.loads((N.ROOT/'scripts/game/new_island_art_views.json').read_text())['views'];views.update(json.loads((H.with_name('cliff-cage-v063')/'native-config.json').read_text())['camera_overrides']);views.update(water_detail=dict(position=[5,180,1.5],target=[0,60,4]));p['review_cameras_local_m']=views;name={'VIEW_WATER':'water_detail','VIEW_BEACH':'beach_to_water','VIEW_OVERHEAD':'lagoon_overhead','VIEW_ARCH':'arch_passage'}[mode];r.update(N.capture_view(p,out,name));r['selected']=s['selected'];r['clip']=s['clip']
   elif mode in ('PERF_FIXED','PERF_ABAB'):
    helper=H/'perf.py';(out/'executed-perf.py').write_bytes(helper.read_bytes());return runpy.run_path(str(helper))['start'](N,s,out,run_id,observe,select,mode=='PERF_ABAB')
   elif mode=='PREPARE':
    assert s['clip']==1;assert not U.EditorAssetLibrary.does_asset_exist(DEST+'/M_WaterPlanar01');mat=U.EditorAssetLibrary.duplicate_asset(s['parent'],DEST+'/M_WaterPlanar01');assert mat;assert not mat.get_editor_property('use_planar_forward_reflections');mat.set_editor_property('use_planar_forward_reflections',True);errors=list(E.recompile_material(mat));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(mat,False);mi=U.EditorAssetLibrary.duplicate_asset(s['material'],DEST+'/MI_WaterPlanar01');E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False);s['candidate']=mi.get_path_name();verify();r.update(result='WATER_PLANAR1_MATERIAL_PREPARED_UNASSIGNED',compile_errors=errors)
   elif mode=='CREATE':
    assert s['clip']==1 and not s.get('actor');a=actors.spawn_actor_from_class(U.PlanarReflection,U.Vector(243669.6,324892.8,0),U.Rotator(pitch=0,yaw=-36.86989764584402,roll=0));assert a;a.set_actor_label('Island02_PlanarReflection_Pilot');a.set_actor_scale3d(U.Vector(6,6.8,1));c=a.get_component_by_class(U.PlanarReflectionComponent);assert c
    cfg=dict(screen_percentage=50,normal_distortion_strength=500.0,prefilter_roughness=.01,extra_fov=0.0,distance_from_plane_fadeout_start=30.0,distance_from_plane_fadeout_end=100.0,angle_from_plane_fade_start=25.0,angle_from_plane_fade_end=45.0,render_scene_two_sided=True,show_preview_plane=False,max_view_distance_override=50000.0,lod_distance_factor=2.0)
    for k,v in cfg.items():c.set_editor_property(k,v)
    c.hide_component(U.find_object(None,s['component']));c.set_visibility(False,False);s['actor']=a.get_path_name();s['planar_component']=c.get_path_name();s['planar_world']=observe()['actors'][s['actor']];verify();r.update(result='WATER_PLANAR1_PREVIEW_CREATED_DISABLED',actor=s['actor'],component=s['planar_component'],properties=properties(c),hidden_component=s['component']);N.write(H/'planar-created.json',r)
   elif mode=='FINISH_CREATE':
    assert s.get('actor') and not s['selected'];c=U.find_object(None,s['planar_component']);c.hide_component(U.find_object(None,s['component']));s['planar_world']=observe()['actors'][s['actor']];verify();r.update(result='WATER_PLANAR1_PREVIEW_CREATED_DISABLED',actor=s['actor'],component=s['planar_component'],properties=properties(c),hidden_component=s['component']);N.write(H/'planar-created.json',r)
   elif mode=='INSPECT_PLANAR':
    a=U.find_object(None,s['actor']);c=U.find_object(None,s['planar_component']);q=a.get_actor_rotation();r.update(result='WATER_PLANAR1_ACTOR_INSPECTED',location=N.xyz(a.get_actor_location()),rotation=dict(pitch=q.pitch,yaw=q.yaw,roll=q.roll),up=N.xyz(a.get_actor_up_vector()),scale=N.xyz(a.get_actor_scale3d()),component_transform=R.encode(c.get_world_transform()),properties=properties(c),rotator_doc=U.Rotator.__doc__);N.write(H/'planar-observed.json',r)
   elif mode=='FIX_HORIZONTAL':
    a=U.find_object(None,s['actor']);a.set_actor_rotation(U.Rotator(pitch=0,yaw=-36.86989764584402,roll=0),False);assert N.xyz(a.get_actor_up_vector())==[0,0,1];s['planar_world']=observe()['actors'][s['actor']];verify();q=a.get_actor_rotation();r.update(result='WATER_PLANAR1_HORIZONTAL_VERIFIED',location=N.xyz(a.get_actor_location()),rotation=dict(pitch=q.pitch,yaw=q.yaw,roll=q.roll),up=N.xyz(a.get_actor_up_vector()),scale=N.xyz(a.get_actor_scale3d()));N.write(H/'planar-horizontal.json',r)
   elif mode=='SCREEN25':
    a=U.find_object(None,s['actor']);assert N.xyz(a.get_actor_up_vector())==[0,0,1];c=U.find_object(None,s['planar_component']);assert c.get_editor_property('screen_percentage')==50;c.set_editor_property('screen_percentage',25);s['planar_world']=observe()['actors'][s['actor']];verify();r.update(result='WATER_PLANAR1_REFLECTION_SCREEN25',properties=properties(c))
   elif mode in ('SELECT_BASELINE','SELECT_CANDIDATE'):
    assert s.get('actor');select(mode=='SELECT_CANDIDATE');verify();r.update(result='WATER_PLANAR1_PREVIEW_SELECTED',selected=s['selected'],properties=properties(U.find_object(None,s['planar_component'])))
   elif mode=='CLOSE':
    if s.get('actor'):
     select(False);assert actors.destroy_actor(U.find_object(None,s['actor']));s.pop('actor');s.pop('planar_world')
    verify();V.C.equal(observe(),s['before'],'Original world restored');dirty=[p.get_path_name() for p in U.EditorLoadingAndSavingUtils.get_dirty_map_packages()];assert set(dirty)<={N.MAP};ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r.update(result='WATER_PLANAR1_RESTORED_CLOSE_REQUESTED',clip=s['clip'],discard_map_preview=dirty);N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
