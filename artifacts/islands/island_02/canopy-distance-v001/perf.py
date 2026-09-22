"""Finite same-camera native timing sequence with complete settings/preview restoration."""
import time,json,traceback

def start(N,s,out,run_id,observe,select,abab=True):
 U=N.U;ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);settings=U.get_default_object(U.load_class(None,'/Script/UnrealEd.EditorPerformanceSettings'));throttle=settings.get_editor_property('bThrottleCPUWhenNotForeground');camera=ed.get_level_viewport_camera_info();before=observe();wanted=s['selected'];cv={k:U.SystemLibrary.get_console_variable_int_value(k) for k in ('r.GPUCsvStatsEnabled','r.GPUStatsEnabled')};phases=['Original','Candidate','Original'] if abab else ['Candidate','Original','Candidate'];start=time.perf_counter();state=dict(active=True,handle=None,index=0,phase='warmup',in_tick=False,run_id=run_id,phase_started=start);s['motion']=state
 def pose():
  p,q=ed.get_level_viewport_camera_info();return dict(position_cm=N.xyz(p),rotation_deg=[q.pitch,q.yaw,q.roll])
 (out/'executed-perf.py').write_bytes(__import__('pathlib').Path(__file__).read_bytes())
 r=dict(result='RUNNING',phases=[],camera=pose(),scope='Mono editor fixed-camera CSV,600frames per phase. ABA changes only the mature-canopy copied meshes with lighter held-distance wood. All other groups and appearance settings remain unchanged. Not VR or played acceptance.');state['record']=r
 def cmd(text):U.SystemLibrary.execute_console_command(ed.get_editor_world(),text)
 def finish(error=None):
  if not state['active']:return
  state['active']=False
  if state['handle'] is not None:U.unregister_slate_post_tick_callback(state['handle']);state['handle']=None
  failures=[]
  try:
   cmd('csvprofile STOP');select(wanted)
   for k,v in cv.items():cmd(k+' '+str(v))
   cmd('csvprofile STARTFILE=');settings.set_editor_property('bThrottleCPUWhenNotForeground',throttle);ed.set_level_viewport_camera_info(*camera);N.module('make_navigation_scene').C.equal(observe(),before,'Canopy timing restores original preview');assert not U.EditorLoadingAndSavingUtils.get_dirty_content_packages()
  except Exception:failures.append(traceback.format_exc())
  r.update(result='CANOPY_DISTANCE_TIMING_RESTORED' if not error and not failures else 'FAIL',error=error,restore_errors=failures,seconds=time.perf_counter()-start);N.write(out/'result.json',r);state.pop('finish',None)
 def tick(delta):
  if state['in_tick']:return
  state['in_tick']=True
  try:
   level.editor_invalidate_viewports();now=time.perf_counter()
   if now-start>180:finish('180second watchdog');return
   if state['phase']=='warmup' and now-state['phase_started']>=4:
    name=run_id+'-'+str(state['index']);assert pose()==r['camera'];N.module('make_navigation_scene').C.equal(observe(),s['after'],'Phase still uses declared meshes after warmup');cmd('csvprofile STARTFILE='+name);cmd('csvprofile FRAMES=600');state.update(phase='measure',frame=U.SystemLibrary.get_frame_count());r['phases'].append(dict(name=name,selected=phases[state['index']],frames=600,started_seconds=now-start,camera=pose(),meshes=[U.find_object(None,g['component']).static_mesh.get_path_name() for g in s['groups']]));N.write(out/'result.json',r)
   elif state['phase']=='measure' and U.SystemLibrary.get_frame_count()-state['frame']>=640:
    p=N.ROOT/'unreal/SeaplaneVR/Saved/Profiling/CSV'/(r['phases'][-1]['name']+'.csv')
    if not p.exists() or '[HasHeaderRowAtEnd],1' not in p.read_text(errors='replace')[-12000:]:return
    r['phases'][-1]['csv']=str(p);state['index']+=1
    if state['index']==len(phases):finish();return
    select(phases[state['index']]);ed.set_level_viewport_camera_info(*camera);state.update(phase='warmup',phase_started=now)
  except Exception:finish(traceback.format_exc())
  finally:state['in_tick']=False
 state['finish']=finish
 try:
  select(phases[0]);ed.set_level_viewport_camera_info(*camera);settings.set_editor_property('bThrottleCPUWhenNotForeground',False)
  for k in cv:cmd(k+' 1')
  state['handle']=U.register_slate_post_tick_callback(tick);N.write(out/'result.json',r);return json.dumps(dict(result='RUNNING',receipt=str(out/'result.json')))
 except Exception:finish(traceback.format_exc());raise
