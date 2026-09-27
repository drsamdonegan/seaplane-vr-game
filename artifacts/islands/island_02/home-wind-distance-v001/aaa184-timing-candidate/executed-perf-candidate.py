"""Finite group ablation, interleaved baseline, with complete visibility/settings restore."""
import time,json,traceback
def start(N,s,out,run_id,verify,terrain_only=False):
 U=N.U;ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);settings=U.get_default_object(U.load_class(None,'/Script/UnrealEd.EditorPerformanceSettings'));throttle=settings.get_editor_property('bThrottleCPUWhenNotForeground');camera=ed.get_level_viewport_camera_info();cv={k:U.SystemLibrary.get_console_variable_int_value(k) for k in ('r.GPUCsvStatsEnabled',)};phases=['baseline','distance_250m','baseline','distance_150m','baseline'];start=time.perf_counter();state=dict(active=True,handle=None,index=0,phase='warmup',in_tick=False,run_id=run_id,phase_started=start);s['timing']=state
 if terrain_only:phases=['baseline','terrain','baseline']
 from pathlib import Path
 (out/'executed-perf-candidate.py').write_bytes(Path(__file__).read_bytes())
 def pose():
  p,q=ed.get_level_viewport_camera_info();return dict(position_cm=N.xyz(p),rotation_deg=[q.pitch,q.yaw,q.roll])
 r=dict(result='RUNNING',phases=[],camera=pose(),scope='Mono editor fixed-camera home WPO distance prototype,600frames per phase,8second warmup. Baselines bracket every hidden group. Differences are diagnostic marginal costs, not additive or an accepted optimization; not VR or played acceptance.');state['record']=r;r['original_settings']=dict(console=cv,throttle=throttle)
 def cmd(text):U.SystemLibrary.execute_console_command(ed.get_editor_world(),text)
 def select(group):
  distance=json.loads((__import__('pathlib').Path(__file__).parent/'config.json').read_text())['distances_cm'].get(group,0)
  for row in s['detail_before']:
   c=U.find_object(None,row['path']);c.set_world_position_offset_disable_distance(distance)
   for i,original in enumerate(row['materials']):
    path=s['root_candidates'].get(original,original) if distance else original
    c.set_material(i,U.load_asset(path))
   # Native non-Nanite proxy caches the cutoff in its constructor. Recreate it;
   # no frame is rendered between these two calls, and shadows remain unchanged.
   c.set_cast_shadow(not row['shadow']);c.set_cast_shadow(row['shadow'])
   assert c.get_editor_property('world_position_offset_disable_distance')==distance
   assert c.get_editor_property('evaluate_world_position_offset')==row['wind']
   assert c.get_editor_property('cast_shadow')==row['shadow']
 def finish(error=None):
  if not state['active']:return
  state['active']=False
  if state['handle'] is not None:U.unregister_slate_post_tick_callback(state['handle']);state['handle']=None
  failures=[]
  try:
   cmd('csvprofile STOP');select('baseline')
   for k,v in cv.items():cmd(k+' '+str(v))
   cmd('csvprofile STARTFILE=');settings.set_editor_property('bThrottleCPUWhenNotForeground',throttle);ed.set_level_viewport_camera_info(*camera);verify()
   assert settings.get_editor_property('bThrottleCPUWhenNotForeground')==throttle
   for k,v in cv.items():assert U.SystemLibrary.get_console_variable_int_value(k)==v
  except Exception:failures.append(traceback.format_exc())
  r.update(result='HOME_WIND_TIMING_RESTORED' if not error and not failures else 'FAIL',error=error,restore_errors=failures,seconds=time.perf_counter()-start);N.write(out/'result.json',r);state.pop('finish',None)
 def tick(delta):
  if state['in_tick']:return
  state['in_tick']=True
  try:
   level.editor_invalidate_viewports();now=time.perf_counter()
   if now-start>300:finish('300second watchdog');return
   if state['phase']=='warmup' and now-state['phase_started']>=8:
    name=run_id+'-'+str(state['index']);assert pose()==r['camera'];cmd('csvprofile STARTFILE='+name);cmd('csvprofile FRAMES=600');state.update(phase='measure',frame=U.SystemLibrary.get_frame_count());r['phases'].append(dict(name=name,hidden_group=phases[state['index']],frames=600,started_seconds=now-start,camera=pose()));N.write(out/'result.json',r)
   elif state['phase']=='measure' and U.SystemLibrary.get_frame_count()-state['frame']>=640:
    p=N.ROOT/'unreal/SeaplaneVR/Saved/Profiling/CSV'/(r['phases'][-1]['name']+'.csv')
    if not p.exists() or '[HasHeaderRowAtEnd],1' not in p.read_text(errors='replace')[-12000:]:return
    assert pose()==r['camera'];r['phases'][-1].update(csv=str(p),end_camera=pose());state['index']+=1
    if state['index']==len(phases):finish();return
    select(phases[state['index']]);state.update(phase='warmup',phase_started=now)
  except Exception:finish(traceback.format_exc())
  finally:state['in_tick']=False
 state['finish']=finish
 try:
  select('baseline');settings.set_editor_property('bThrottleCPUWhenNotForeground',False)
  for k in cv:cmd(k+' 1')
  state['handle']=U.register_slate_post_tick_callback(tick);N.write(out/'result.json',r);return json.dumps(dict(result='RUNNING',receipt=str(out/'result.json')))
 except Exception:finish(traceback.format_exc());raise
