"""Finite native water-level camera motion with sequential, unaltered engine captures."""
from pathlib import Path
import time,math,json,traceback,os
H=Path(__file__).parent
def start(N,s,out,run_id,observe):
 U=N.U;ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);settings=U.get_default_object(U.load_class(None,'/Script/UnrealEd.EditorPerformanceSettings'));camera=ed.get_level_viewport_camera_info();game=level.editor_get_game_view();throttle=settings.get_editor_property('bThrottleCPUWhenNotForeground');dirty=sorted(p.get_path_name() for p in U.EditorLoadingAndSavingUtils.get_dirty_map_packages());config=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());a=N.local_world(config,[0,122,3.2]);b=N.local_world(config,[4,172,3.2]);aim=N.local_world(config,[0,230,5]);started=time.perf_counter();state=dict(active=True,handle=None,run_id=run_id,in_tick=False,pending=None,last_request=-1);s['motion']=state;r=dict(result='RUNNING',pid=os.getpid(),scope='Actual sequential monoscopic editor images during water-level camera movement. Native animation at recorded capture times; not full-frame-rate footage, physical taxi, stereo or performance acceptance.',start_local_m=[0,122,3.2],end_local_m=[4,172,3.2],samples=[]);state['record']=r
 def finish(error=None):
  if not state['active']:return
  state['active']=False
  if state['handle'] is not None:U.unregister_slate_post_tick_callback(state['handle']);state['handle']=None
  failures=[]
  try:
   settings.set_editor_property('bThrottleCPUWhenNotForeground',throttle);ed.set_level_viewport_camera_info(*camera);level.editor_set_game_view(game);N.module('make_navigation_scene').C.equal(observe(),s['after'],'Native moving review restores whole world');assert not U.EditorLoadingAndSavingUtils.get_dirty_content_packages();assert sorted(p.get_path_name() for p in U.EditorLoadingAndSavingUtils.get_dirty_map_packages())==dirty
  except Exception:failures.append(traceback.format_exc())
  r.update(result='WATER_POLISH1_MOTION_RESTORED' if not error and not failures else 'FAIL',error=error,restore_errors=failures,elapsed_seconds=time.perf_counter()-started);N.write(out/'result.json',r);state.pop('finish',None)
 def tick(delta):
  if state['in_tick']:return
  state['in_tick']=True
  try:
   t=time.perf_counter()-started
   if t>50:finish('50-second capture watchdog');return
   if state['pending']:
    p=Path(state['pending']['image'])
    if not p.exists():return
    with p.open('rb') as stream:stream.seek(-12,2);tail=stream.read()
    if tail!=b'\x00\x00\x00\x00IEND\xaeB`\x82':return
    state['pending'].update(sha256=N.sha(p),completed_seconds=t);r['samples'].append(state['pending']);state['pending']=None;N.write(out/'result.json',r)
   if t>=17:finish();return
   f=min(1.,max(0.,(t-3)/12));pos=a+(b-a)*f;d=aim-pos;rot=U.Rotator(pitch=math.degrees(math.atan2(d.z,math.hypot(d.x,d.y))),yaw=math.degrees(math.atan2(d.y,d.x)),roll=0);ed.set_level_viewport_camera_info(pos,rot);level.editor_invalidate_viewports()
   if t>=2 and t-state['last_request']>=.25:
    p=out/('frame-'+str(len(r['samples'])).zfill(3)+'.png');U.AutomationLibrary.take_high_res_screenshot(1280,900,str(p));state['last_request']=t;state['pending']=dict(image=str(p),request_seconds=t,engine_frame=U.SystemLibrary.get_frame_count(),position_cm=N.xyz(pos),rotation_deg=[rot.pitch,rot.yaw,rot.roll],fraction=f)
  except Exception:finish(traceback.format_exc())
  finally:state['in_tick']=False
 state['finish']=finish
 try:
  assert U.AutomationLibrary.get_editor_active_viewport_view_mode()==U.ViewModeIndex.VMI_LIT;settings.set_editor_property('bThrottleCPUWhenNotForeground',False);level.editor_set_game_view(True);state['handle']=U.register_slate_post_tick_callback(tick);N.write(out/'result.json',r);return json.dumps(dict(result='RUNNING',receipt=str(out/'result.json')))
 except Exception:finish(traceback.format_exc());raise
