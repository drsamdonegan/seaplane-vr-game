"""ABAB material comparison in one unchanged scene, camera and viewport."""
from pathlib import Path
import time,json,math,traceback,copy
H=Path(__file__).parent
def start(N,s,out,run_id,observe):
 U=N.U;ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);settings=U.get_default_object(U.load_class(None,'/Script/UnrealEd.EditorPerformanceSettings'));oldthrottle=settings.get_editor_property('bThrottleCPUWhenNotForeground');camera=ed.get_level_viewport_camera_info();game=level.editor_get_game_view();before=observe();dirty=sorted(p.get_path_name() for p in U.EditorLoadingAndSavingUtils.get_dirty_map_packages());cv={k:U.SystemLibrary.get_console_variable_int_value(k) for k in ('r.GPUCsvStatsEnabled','r.GPUStatsEnabled')};c=U.find_object(None,s['component']);base=s['before']['actors'][s['actor']]['components'][s['component']];final=s['after']['actors'][s['actor']]['components'][s['component']];config=json.loads((H.parent.with_name('massing-v035')/'runtime-config.json').read_text());view=dict(position=[-22,228,3.0],target=[-25,232,1.5]);pos=N.local_world(config,view['position']);d=N.local_world(config,view['target'])-pos;rot=U.Rotator(pitch=math.degrees(math.atan2(d.z,math.hypot(d.x,d.y))),yaw=math.degrees(math.atan2(d.y,d.x)),roll=0);started=time.perf_counter();state=dict(active=True,handle=None,index=0,phase='warmup',in_tick=False,run_id=run_id,phase_started=started);s['motion']=state
 r=dict(result='RUNNING',scope='Four alternating 600-frame material captures at the same beach close camera in the same monoscopic editor. No screenshots during measurement. Not packaged/VR or statistical acceptance.',camera=view,baseline='Current ShoreFinish01 terrain and sand contact',candidate='BeachFoot02 terrain, isolated contact blend section',bindings=1,phases=[]);state['record']=r
 def select(candidate):
  target=final if candidate else base;c.set_static_mesh(U.load_asset(target['mesh']));c.set_editor_property('override_materials',[U.load_asset(x) if x else None for x in target['override_materials']])
 def selection_proof():
  target=final if state['index']%2==1 else base;assert c.static_mesh.get_path_name()==target['mesh'];assert [m.get_path_name() for m in c.get_materials()]==target['materials'];assert [m.get_path_name() if m else None for m in c.get_editor_property('override_materials')]==target['override_materials'];return dict(component=c.get_path_name(),mesh=target['mesh'],materials=target['materials'])
 def cmd(t):U.SystemLibrary.execute_console_command(ed.get_editor_world(),t)
 def actual_camera():
  p,q=ed.get_level_viewport_camera_info();record=dict(position_cm=N.xyz(p),rotation_deg=[q.pitch,q.yaw,q.roll]);assert math.dist(N.xyz(p),N.xyz(pos))<.02;assert max(abs(a-b) for a,b in zip(record['rotation_deg'],[rot.pitch,rot.yaw,rot.roll]))<.001;return record
 def finish(error=None):
  if not state['active']:return
  state['active']=False
  if state['handle'] is not None:U.unregister_slate_post_tick_callback(state['handle']);state['handle']=None
  failures=[]
  try:
   cmd('csvprofile STOP');select(True)
   for k,v in cv.items():cmd(f'{k} {v}')
   cmd('csvprofile STARTFILE=');settings.set_editor_property('bThrottleCPUWhenNotForeground',oldthrottle);ed.set_level_viewport_camera_info(*camera);level.editor_set_game_view(game);actual=observe();expected=copy.deepcopy(before)
   N.module('make_navigation_scene').C.equal(actual,expected,'Full world restored exactly after mesh/material comparison');assert not U.EditorLoadingAndSavingUtils.get_dirty_content_packages();assert sorted(p.get_path_name() for p in U.EditorLoadingAndSavingUtils.get_dirty_map_packages())==dirty
  except Exception:failures.append(traceback.format_exc())
  r.update(result='BEACH_FOOT2_ABAB_RESTORED' if not error and not failures else 'FAIL',error=error,restore_errors=failures,seconds=time.perf_counter()-started);N.write(out/'result.json',r);state.pop('finish',None)
 def tick(delta):
  if state['in_tick']:return
  state['in_tick']=True
  try:
   level.editor_invalidate_viewports();now=time.perf_counter()
   if now-started>120:finish('120-second watchdog');return
   if state['phase']=='warmup' and now-state['phase_started']>=4:
    name=run_id+'-'+str(state['index'])+('-baseline' if state['index']%2==0 else '-candidate');pose=actual_camera();selected=selection_proof();cmd('csvprofile STARTFILE='+name);cmd('csvprofile FRAMES=600');state.update(phase='measure',first_frame=U.SystemLibrary.get_frame_count());r['phases'].append(dict(name=name,kind='baseline' if state['index']%2==0 else 'candidate',selection=selected,requested_frames=600,started_frame=state['first_frame'],started_seconds=now-started,camera_at_start=pose));N.write(out/'result.json',r)
   elif state['phase']=='measure' and U.SystemLibrary.get_frame_count()-state['first_frame']>=640:
    p=N.ROOT/'unreal/SeaplaneVR/Saved/Profiling/CSV'/(r['phases'][-1]['name']+'.csv')
    if not p.exists() or '[HasHeaderRowAtEnd],1' not in p.read_text(errors='replace')[-12000:]:return
    r['phases'][-1]['csv']=str(p);r['phases'][-1]['camera_at_end']=actual_camera();state['index']+=1
    if state['index']==4:finish();return
    select(state['index']%2==1);state.update(phase='warmup',phase_started=now)
  except Exception:finish(traceback.format_exc())
  finally:state['in_tick']=False
 state['finish']=finish
 try:
  select(False);settings.set_editor_property('bThrottleCPUWhenNotForeground',False);level.editor_set_game_view(True);ed.set_level_viewport_camera_info(pos,rot)
  for k in cv:cmd(k+' 1')
  state['phase_started']=time.perf_counter();state['handle']=U.register_slate_post_tick_callback(tick);N.write(out/'result.json',r);return json.dumps(dict(result='RUNNING',receipt=str(out/'result.json')))
 except Exception:finish(traceback.format_exc());raise
