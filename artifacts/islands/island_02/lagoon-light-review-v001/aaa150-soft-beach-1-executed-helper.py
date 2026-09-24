"""Isolate local lagoon fill contribution without saving scene changes."""
from pathlib import Path
import json,gzip,re,os,copy,traceback,struct
H=Path(__file__).parent;P=H.with_name('shore-release-v001');KEY='_island02_lagoon_light1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def norm(w):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(w)))
def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);observe=lambda:O.observe(U,V);s=getattr(U,KEY,None)
 assert read(N.ROOT/'gates/mcp/aaa150-lagoon-light-native-1/editor-process.json')['pid']==os.getpid()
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
   elif mode.startswith('VIEW_'):
    name=mode.removeprefix('VIEW_').lower();p=read(H.with_name('massing-v035')/'runtime-config.json');p['review_cameras_local_m']=read(N.ROOT/'scripts/game/new_island_art_views.json')['views'];p['review_cameras_local_m'].update(read(P/'views.json'));r.update(N.capture_view(p,out,name));r['fill_intensity']=U.find_object(None,s['fill']).get_editor_property('intensity')
   elif mode=='CLOSE':
    fill(s['intensity']);V.C.equal(norm(s['after']),norm(s['before']),'Full production world restored');assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);verify();N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='LAGOON_LIGHT_RESTORED_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  verify();N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
