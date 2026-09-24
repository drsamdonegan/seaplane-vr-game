"""Compare two saved maps from the same aerial camera, with bounded warmup and exact restoration."""
from pathlib import Path
import time,json,math,traceback
H=Path(__file__).parent
def start(N,s,out,run_id,observe):
 U=N.U;ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);settings=U.get_default_object(U.load_class(None,'/Script/UnrealEd.EditorPerformanceSettings'));oldthrottle=settings.get_editor_property('bThrottleCPUWhenNotForeground');camera=ed.get_level_viewport_camera_info();game=level.editor_get_game_view();before=observe();cv={k:U.SystemLibrary.get_console_variable_int_value(k) for k in ('r.GPUCsvStatsEnabled','r.GPUStatsEnabled')};retained=s['active_map'];parent=json.loads((H.with_name('arrival-camp-v001')/'study-manifest.json').read_text())['map'];config=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());view=json.loads((N.ROOT/'scripts/game/new_island_art_views.json').read_text())['views']['whole_island'];pos=N.local_world(config,view['position']);d=N.local_world(config,view['target'])-pos;rot=U.Rotator(pitch=math.degrees(math.atan2(d.z,math.hypot(d.x,d.y))),yaw=math.degrees(math.atan2(d.y,d.x)),roll=0);started=time.perf_counter();state=dict(active=True,handle=None,phase=0,in_tick=False,run_id=run_id,phase_started=started);s['motion']=state;r=dict(result='RUNNING',scope='Two saved maps, same whole-island aerial camera and monoscopic editor settings. Not packaged or VR acceptance.',camera=view,baseline_map=parent,candidate_map=retained,events=[]);state['record']=r
 def cmd(t):U.SystemLibrary.execute_console_command(ed.get_editor_world(),t)
 def load(path):
  assert U.EditorLoadingAndSavingUtils.load_map(path);level.editor_set_game_view(True);ed.set_level_viewport_camera_info(pos,rot);level.editor_invalidate_viewports()
 def finish(error=None):
  if not state['active']:return
  state['active']=False
  if state['handle'] is not None:U.unregister_slate_post_tick_callback(state['handle'])
  failures=[]
  try:
   cmd('csvprofile STOP')
   if ed.get_editor_world().get_outermost().get_path_name()!=retained:load(retained)
   for k,v in cv.items():cmd(f'{k} {v}')
   cmd('csvprofile STARTFILE=');settings.set_editor_property('bThrottleCPUWhenNotForeground',oldthrottle);ed.set_level_viewport_camera_info(*camera);level.editor_set_game_view(game);N.module('make_navigation_scene').C.equal(observe(),before,'Performance restores full saved world');assert not U.EditorLoadingAndSavingUtils.get_dirty_content_packages() and not U.EditorLoadingAndSavingUtils.get_dirty_map_packages()
  except Exception:failures.append(traceback.format_exc())
  r.update(result='COVE_INTEGRATION_EDITOR_AB_RESTORED' if not error and not failures else 'FAIL',error=error,restore_errors=failures,seconds=time.perf_counter()-started);N.write(out/'result.json',r);state.pop('finish',None)
 def event(name):r['events'].append(dict(name=name,seconds=time.perf_counter()-started,frame=U.SystemLibrary.get_frame_count()));state['phase_started']=time.perf_counter()
 def tick(delta):
  if state['in_tick']:return
  state['in_tick']=True
  try:
   elapsed=time.perf_counter()-state['phase_started'];level.editor_invalidate_viewports()
   if time.perf_counter()-started>70:finish('watchdog');return
   if elapsed>=8 and state['phase']==0:cmd('csvprofile STARTFILE='+run_id+'-baseline');cmd('csvprofile START');state['phase']=1;event('baseline_start')
   elif elapsed>=12 and state['phase']==1:cmd('csvprofile STOP');load(retained);state['phase']=2;event('candidate_warmup')
   elif elapsed>=8 and state['phase']==2:cmd('csvprofile STARTFILE='+run_id+'-cove');cmd('csvprofile START');state['phase']=3;event('candidate_start')
   elif elapsed>=12 and state['phase']==3:finish()
  except Exception:finish(traceback.format_exc())
  finally:state['in_tick']=False
 state['finish']=finish
 try:
  load(parent);settings.set_editor_property('bThrottleCPUWhenNotForeground',False)
  for k in cv:cmd(k+' 1')
  state['phase_started']=time.perf_counter();state['handle']=U.register_slate_post_tick_callback(tick);N.write(out/'result.json',r);return json.dumps(dict(result='RUNNING',receipt=str(out/'result.json')))
 except Exception:finish(traceback.format_exc());raise
