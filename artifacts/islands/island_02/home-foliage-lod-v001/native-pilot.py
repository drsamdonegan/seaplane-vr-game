"""Observe actual HISM draw LODs using Epic's one-frame diagnostic; no saved scene edits."""
from pathlib import Path
import json,gzip,re,os,runpy,copy,traceback,time
H=Path(__file__).parent;PREV=H.with_name('near-leaf-family-v001');KEY='_home_foliage_lod_189'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def normal(x):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(x)))
def main(N,mode,run_id):
 U=N.U;ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');s=getattr(U,KEY,None)
 assert os.getpid()==read(N.ROOT/'gates/mcp/aaa189-home-foliage-native-1/editor-process.json')['pid']
 N.clean_world(mode=='OPEN');out=H/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());result=dict(mode=mode,pid=os.getpid())
 settings=U.get_default_object(U.load_class(None,'/Script/UnrealEd.EditorPerformanceSettings'))
 def observe():return normal(O.observe(U,V))
 def verify():
  V.C.equal(observe(),s['after'],'Only explicitly selected pilot mesh bindings may differ');assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')=='7dd1ae6abcef653c3a1b4846b6880a99966d77bce6043e8f55ad1a863c0c42c7'
 def pose():
  p,r=ed.get_level_viewport_camera_info();return dict(position_cm=N.xyz(p),rotation_deg=[r.pitch,r.yaw,r.roll])
 def select(which):
  assert which in ('baseline','pilot');expected=copy.deepcopy(s['before']);prepared=read(PREV/'prepared.json')
  for row in read(PREV/'family-inputs.json'):
   c=U.find_object(None,row['component']);target=prepared[row['name']]['after']['path'] if which=='pilot' and row['name'] in prepared else row['mesh'];mesh=U.load_asset(target)
   if c.static_mesh!=mesh:assert c.set_static_mesh(mesh)
   expected['actors'][c.get_owner().get_path_name()]['components'][row['component']]['mesh']=mesh.get_path_name()
  s.update(after=expected,selected=which);verify()
 try:
  if mode=='OPEN':
   assert not s;before=observe();expected=normal(json.loads(gzip.decompress((H.with_name('sky-streak-v001')/'production-world.json.gz').read_bytes())));V.C.equal(before,expected,'Fresh original625actor production world')
   s=dict(before=before,after=before,selected='baseline',camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),throttle=settings.get_editor_property('bThrottleCPUWhenNotForeground'));setattr(U,KEY,s)
   T=runpy.run_path(str(H.with_name('terrain-distance-v001')/'mesh-tools.py'));B=runpy.run_path(str(H.with_name('canopy-distance-v001')/'mesh-tools.py'));fresh=[]
   for name,row in read(PREV/'prepared.json').items():
    mesh=U.load_asset(row['after']['path']);assert N.sha(Path(row['asset']))==row['sha256'];V.C.equal(T['facts'](N,mesh),row['after'],'Saved candidate metadata exact')
    if row.get('reused_pilot'):sig=H.with_name('near-leaf-geometry-v001')/'aaa187-import/candidate-signatures.json'
    else:
     folders=[p.parent for p in PREV.glob('aaa188-runtime-*/candidate-signatures.json') if read(p.parent/'metadata.json')['after']['path']==row['after']['path']];assert len(folders)==1;sig=folders[0]/'candidate-signatures.json'
    V.C.equal([B['signature'](N,mesh,i) for i in range(4)],read(sig),'Saved candidate full buffers exact');fresh.append(dict(name=name,path=mesh.get_path_name(),sha256=row['sha256']))
   N.write(H/'fresh-saved-verification.json',dict(result='FOUR_SAVED_NEAR_LEAF_PROTOTYPES_FRESH_VERIFIED',pid=os.getpid(),meshes=fresh))
   cvars={}
   for k in ['foliage.ForceLOD','foliage.OnlyLOD','foliage.DitheredLOD','foliage.OverestimateLOD','foliage.DisableCull','foliage.CullAll','foliage.MaxTrianglesToRender','foliage.LODDistanceScale','foliage.MinimumScreenSize','foliage.DensityScale','r.ViewDistanceScale','r.StaticMeshLODDistanceScale','r.Shadow.CSM.MaxCascades']:
    cvars[k]=U.SystemLibrary.get_console_variable_float_value(k)
   N.write(H/'native-settings.json',dict(cvars=cvars,original_throttle=s['throttle'],scope='Observed, not changed; background throttling temporarily disabled for reliable frame capture'))
   settings.set_editor_property('bThrottleCPUWhenNotForeground',False);verify();result.update(result='HOME_FOLIAGE_DIAGNOSIS_OPEN',fresh_prototypes=4)
  elif mode.startswith('SELECT_'):
   assert s;verify();select(mode[7:].lower());result.update(result='PILOT_SELECTION_SET',selected=s['selected'])
  elif mode.startswith('POSE_'):
   assert s;verify();name=mode[5:].lower();views=read(H/'views.json');v=views[name];p=U.Vector(*v['position_cm'])
   if 'target_cm' in v:r=U.MathLibrary.find_look_at_rotation(p,U.Vector(*v['target_cm']))
   else:
    pitch,yaw,roll=v['rotation_deg'];r=U.Rotator(pitch=pitch,yaw=yaw,roll=roll)
   ed.set_level_viewport_camera_info(p,r);level.editor_set_game_view(True);level.editor_invalidate_viewports();s['view']=name;result.update(result='DIAGNOSTIC_CAMERA_SET',view=name,camera=pose())
  elif mode=='LOG':
   assert s and s.get('view');verify();marker='AAA189_FOLIAGE_FRAME '+run_id+' '+s['selected']+' '+s['view'];U.log(marker);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'foliage.LogFoliageFrame');level.editor_invalidate_viewports();result.update(result='NATIVE_FOLIAGE_FRAME_REQUESTED',marker=marker,selection=s['selected'],view=s['view'],camera=pose(),frame=U.SystemLibrary.get_frame_count())
  elif mode=='PROFILE_PREPARE':
   assert s and s['selected']=='baseline' and not s.get('profile_cvars');verify()
   targets={'r.ShowMaterialDrawEvents':1,'r.ProfileGPU.ShowUI':0,'r.ProfileGPU.Sort':0,'r.ProfileGPU.ThresholdPercent':0,'r.ProfileGPU.TableFormatting':0,'r.ProfileGPU.ShowLeafEvents':1,'r.ProfileGPU.ShowHeader':1}
   s['profile_cvars']={k:U.SystemLibrary.get_console_variable_float_value(k) for k in targets};N.write(H/'profile-original-cvars.json',s['profile_cvars'])
   for k,v in targets.items():U.SystemLibrary.execute_console_command(ed.get_editor_world(),k+' '+str(v));assert U.SystemLibrary.get_console_variable_float_value(k)==v
   result.update(result='GPU_PROFILE_DIAGNOSTICS_PREPARED',original=s['profile_cvars'],targets=targets)
  elif mode=='PROFILE_CAPTURE':
   assert s and s['selected']=='baseline' and s.get('profile_cvars');verify();marker='AAA189_GPU_PROFILE '+run_id+' '+s['view'];U.log(marker);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'ProfileGPU');level.editor_invalidate_viewports();result.update(result='GPU_PROFILE_REQUESTED',marker=marker,camera=pose(),view=s['view'])
  elif mode=='PROFILE_WAKE':
   assert s and s.get('profile_cvars') and not s.get('profile_tick');verify();s['profile_deadline']=time.perf_counter()+180
   def tick(delta):
    if time.perf_counter()>s['profile_deadline']:
     U.unregister_slate_post_tick_callback(s['profile_tick']);s['profile_tick']=None
     for k,v in s['profile_cvars'].items():U.SystemLibrary.execute_console_command(ed.get_editor_world(),k+' '+str(v))
     s['profile_cvars']=None;N.write(H/'profile-watchdog.json',dict(result='PROFILE_WATCHDOG_RESTORED'));return
    level.editor_invalidate_viewports()
   s['profile_tick']=U.register_slate_post_tick_callback(tick);result.update(result='BOUNDED_CONTINUOUS_SCENE_INVALIDATION',watchdog_seconds=180)
  elif mode=='PROFILE_FINISH':
   assert s and s.get('profile_cvars');verify()
   if s.get('profile_tick'):U.unregister_slate_post_tick_callback(s['profile_tick']);s['profile_tick']=None
   for k,v in s['profile_cvars'].items():U.SystemLibrary.execute_console_command(ed.get_editor_world(),k+' '+str(v));assert U.SystemLibrary.get_console_variable_float_value(k)==v
   s['profile_cvars']=None;result.update(result='GPU_PROFILE_SETTINGS_RESTORED')
  elif mode=='CLOSE':
   assert s and not s.get('profile_cvars');select('baseline');assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);N.clean_world();verify();settings.set_editor_property('bThrottleCPUWhenNotForeground',s['throttle']);assert settings.get_editor_property('bThrottleCPUWhenNotForeground')==s['throttle'];ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);result.update(result='HOME_FOLIAGE_PRODUCTION_RESTORED_CLOSED');N.write(out/'result.json',result);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(result)
  else:raise ValueError(mode)
  N.write(out/'result.json',result);return json.dumps(result)
 except Exception:result['error']=traceback.format_exc();N.write(out/'result.json',result);raise
