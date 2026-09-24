from pathlib import Path
import time,json,math,traceback,os
H=Path(__file__).parent
def start(N,s,out,run_id,observe):
 U=N.U;ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);settings=U.get_default_object(U.load_class(None,'/Script/UnrealEd.EditorPerformanceSettings'));oldthrottle=settings.get_editor_property('bThrottleCPUWhenNotForeground');camera=ed.get_level_viewport_camera_info();game=level.editor_get_game_view();world=ed.get_editor_world();before=observe();cv={k:U.SystemLibrary.get_console_variable_int_value(k) for k in ('r.GPUCsvStatsEnabled','r.GPUStatsEnabled')};J=N.module('new_island_jetty_native');comps=[a.static_mesh_component for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors() if a.get_actor_label().startswith('Island02_Camp_')];assert len(comps)==3 and all(c.is_visible() for c in comps);jetty=J.owned_actors()[0];jetty_comps=list(jetty.get_components_by_class(U.StaticMeshComponent));retained={c.get_name():list(c.get_editor_property('override_materials')) for c in jetty_comps}
 p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());pos=N.local_world(p,[-9,215,2.8]);d=N.local_world(p,[9,236,4])-pos;rot=U.Rotator(pitch=math.degrees(math.atan2(d.z,math.hypot(d.x,d.y))),yaw=math.degrees(math.atan2(d.y,d.x)),roll=0);started=time.perf_counter();state=dict(active=True,handle=None,phase=0,in_tick=False,run_id=run_id);s['motion']=state;r=dict(result='RUNNING',scope='Monoscopic editor A/B, same camp/jetty arrival camera; not packaged or VR acceptance',events=[]);state['record']=r
 def cmd(t):U.SystemLibrary.execute_console_command(world,t)
 def visible(value):
  for c in comps:c.set_visibility(value)
  for c in jetty_comps:
   c.set_editor_property('override_materials',retained[c.get_name()] if value else [])
 def finish(error=None):
  if not state['active']:return
  state['active']=False
  if state['handle'] is not None:U.unregister_slate_post_tick_callback(state['handle'])
  failures=[]
  try:
   cmd('csvprofile STOP');visible(True)
   for k,v in cv.items():cmd(f'{k} {v}')
   cmd('csvprofile STARTFILE=');settings.set_editor_property('bThrottleCPUWhenNotForeground',oldthrottle);ed.set_level_viewport_camera_info(*camera);level.editor_set_game_view(game);N.module('make_navigation_scene').C.equal(observe(),before,'Perf restores complete world')
  except Exception:failures.append(traceback.format_exc())
  r.update(result='ARRIVAL_CAMP_EDITOR_AB_RESTORED' if not error and not failures else 'FAIL',error=error,restore_errors=failures,seconds=time.perf_counter()-started);N.write(out/'result.json',r);state.pop('finish',None)
 def event(name):r['events'].append(dict(name=name,seconds=time.perf_counter()-started,frame=U.SystemLibrary.get_frame_count()))
 def tick(delta):
  if state['in_tick']:return
  state['in_tick']=True
  try:
   t=time.perf_counter()-started;level.editor_invalidate_viewports()
   if t>50:finish('watchdog');return
   if t>=4 and state['phase']==0:cmd('csvprofile STARTFILE='+run_id+'-baseline');cmd('csvprofile START');state['phase']=1;event('baseline_start')
   elif t>=14 and state['phase']==1:cmd('csvprofile STOP');visible(True);state['phase']=2;event('arrival_warmup')
   elif t>=19 and state['phase']==2:cmd('csvprofile STARTFILE='+run_id+'-arrival');cmd('csvprofile START');state['phase']=3;event('arrival_start')
   elif t>=29 and state['phase']==3:finish()
  except Exception:finish(traceback.format_exc())
  finally:state['in_tick']=False
 state['finish']=finish
 try:
  visible(False);settings.set_editor_property('bThrottleCPUWhenNotForeground',False);level.editor_set_game_view(True);ed.set_level_viewport_camera_info(pos,rot)
  for k in cv:cmd(k+' 1')
  state['handle']=U.register_slate_post_tick_callback(tick);N.write(out/'result.json',r);return json.dumps(dict(result='RUNNING',receipt=str(out/'result.json')))
 except Exception:finish(traceback.format_exc());raise
