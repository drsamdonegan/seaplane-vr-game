"""Isolate local lagoon fill contribution without saving scene changes."""
from pathlib import Path
import json,gzip,re,os,copy,traceback,struct
H=Path(__file__).parent;P=H.with_name('shore-release-v001');KEY='_island02_lagoon_light1'
TRIAL='/Game/SeaplaneVR/Islands/Island02/LagoonLight_V1Trial/L_LagoonLight01'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def norm(w):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(w)))
def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);observe=lambda:O.observe(U,V);s=getattr(U,KEY,None)
 assert os.getpid() in {read(p)['pid'] for p in (N.ROOT/'gates/mcp').glob('aaa150-lagoon-light-native-*/editor-process.json')}
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 def verify():
  N.clean_world(False);V.C.equal(norm(observe()),norm(s['after']),'Only declared local fill intensity changes');assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==read(P/'production-manifest.json')['map_sha256']
 def fill(value):
  c=U.find_object(None,s['fill']);c.set_intensity(value);expected=struct.unpack('f',struct.pack('f',value))[0];assert c.get_editor_property('intensity')==expected
  s['after']['actors'][c.get_owner().get_path_name()]['components'][c.get_path_name()]['lighting_settings']['intensity']=str(expected)
 try:
  if mode=='OPEN':
   assert not s;N.clean_world();actual=observe();V.C.equal(norm(actual),norm(json.loads(gzip.decompress((P/'production-world.json.gz').read_bytes()))),'Canonical AAA145 full625actor world exact')
   actor=next(a for a in actual['actors'].values() if a['label']=='Island02_CoveFill_BeachBounce');cp=next(k for k,c in actor['components'].items() if c['class'].endswith('.PointLightComponent'));c=U.find_object(None,cp)
   s=dict(pid=os.getpid(),before=actual,after=copy.deepcopy(actual),camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),fill=cp,intensity=c.get_editor_property('intensity'));setattr(U,KEY,s)
   lights=[]
   keys=['intensity','cast_shadows','attenuation_radius','light_falloff_exponent','use_inverse_squared_falloff','specular_scale','indirect_lighting_intensity','dynamic_shadow_distance_movable_light','dynamic_shadow_cascades','cascade_distribution_exponent','shadow_bias','shadow_slope_bias','contact_shadow_length','source_angle','lower_hemisphere_is_black','occlusion_max_distance','occlusion_exponent','occlusion_contrast']
   for a in actual['actors'].values():
    for path,info in a['components'].items():
     if info['class'].endswith(('.PointLightComponent','.SkyLightComponent','.DirectionalLightComponent')):
      obj=U.find_object(None,path);settings={};unsupported=[]
      for k in keys:
       try:settings[k]=str(obj.get_editor_property(k))
       except Exception:unsupported.append(k)
      lights.append(dict(label=a['label'],path=path,settings=settings,unsupported=unsupported))
   r.update(result='LAGOON_LIGHT_INSPECTED',actors=len(actual['actors']),fill=cp,intensity=s['intensity'],lights=lights);N.write(H/'native-inspection.json',r)
  else:
   assert s and s['pid']==os.getpid()
   if mode=='ADOPT_SOFT_READBACK':
    c=U.find_object(None,s['fill']);expected=struct.unpack('f',struct.pack('f',0.9))[0];assert c.get_editor_property('intensity')==expected
    s['after']['actors'][c.get_owner().get_path_name()]['components'][c.get_path_name()]['lighting_settings']['intensity']=str(expected)
   verify()
   if mode=='FILL_OFF':fill(0.0);r['result']='LOCAL_FILL_OFF_TRANSIENT'
   elif mode=='SOFT_FILL':fill(0.9);r['result']='SOFT_LOCAL_FILL_TRANSIENT'
   elif mode=='ADOPT_SOFT_READBACK':r['result']='FLOAT32_READBACK_VERIFIED'
   elif mode=='RESTORE':fill(s['intensity']);r['result']='LOCAL_FILL_RESTORED'
   elif mode=='SAVE_TRIAL':
    assert read(H/'visual-review.json')['decision']=='retain_soft_fill_candidate';assert U.find_object(None,s['fill']).get_editor_property('intensity')==struct.unpack('f',struct.pack('f',0.9))[0];assert not U.EditorAssetLibrary.does_asset_exist(TRIAL)
    candidate=norm(observe());(H/'candidate-world.json.gz').write_bytes(gzip.compress(json.dumps(candidate).encode(),mtime=0))
    assert U.EditorLoadingAndSavingUtils.save_map(ed.get_editor_world(),TRIAL);assert U.EditorLoadingAndSavingUtils.load_map(TRIAL)
    reopened=norm(json.loads(json.dumps(observe()).replace(TRIAL,N.MAP).replace('.L_LagoonLight01:','.L_IslandJourney_V1:')))
    V.C.equal(reopened,candidate,'Saved and reopened trial exact except map identity')
    packages={str(p.relative_to(N.ROOT)).replace('\\','/'):N.sha(p) for p in (N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/LagoonLight_V1Trial').rglob('*') if p.suffix in ('.umap','.uasset')}
    N.write(H/'candidate-manifest.json',dict(result='SOFT_FILL_SAVED_REOPENED',map=TRIAL,packages=packages,fill_before=3.0,fill_after=struct.unpack('f',struct.pack('f',0.9))[0],candidate_world_sha256=N.sha(H/'candidate-world.json.gz'),production_promoted=False,whole_goal_accepted=False))
    assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);s['after']=copy.deepcopy(s['before']);r['result']='SOFT_FILL_TRIAL_SAVED_PRODUCTION_RESTORED'
   elif mode=='CHECK_SAVED':
    manifest=read(H/'candidate-manifest.json')
    for p,d in manifest['packages'].items():assert N.sha(N.ROOT/p)==d
    assert U.EditorLoadingAndSavingUtils.load_map(TRIAL)
    actual=norm(json.loads(json.dumps(observe()).replace(TRIAL,N.MAP).replace('.L_LagoonLight01:','.L_IslandJourney_V1:')))
    V.C.equal(actual,norm(json.loads(gzip.decompress((H/'candidate-world.json.gz').read_bytes()))),'Fresh saved candidate exact')
    assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);s['after']=copy.deepcopy(s['before']);r.update(result='SAVED_SOFT_FILL_VERIFIED',candidate_map=TRIAL,packages=manifest['packages']);N.write(H/('saved-check-'+str(os.getpid())+'.json'),r)
   elif mode.startswith('VIEW_'):
    name=mode.removeprefix('VIEW_').lower();p=read(H.with_name('massing-v035')/'runtime-config.json');p['review_cameras_local_m']=read(N.ROOT/'scripts/game/new_island_art_views.json')['views'];p['review_cameras_local_m'].update(read(P/'views.json'));r.update(N.capture_view(p,out,name));r['fill_intensity']=U.find_object(None,s['fill']).get_editor_property('intensity')
   elif mode=='CLOSE':
    fill(s['intensity']);V.C.equal(norm(s['after']),norm(s['before']),'Full production world restored');assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);verify();N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='LAGOON_LIGHT_RESTORED_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  verify();N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
