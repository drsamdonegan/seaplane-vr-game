"""Bounded same-camera editor A/B; no gameplay or headset performance claim."""
from pathlib import Path
import time,json,math,traceback,os
H=Path(__file__).parent
def start(N,s,out,run_id,observe):
 U=N.U;ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);perf=U.get_default_object(U.load_class(None,'/Script/UnrealEd.EditorPerformanceSettings'));old=json.loads((H/'inspection.json').read_text());proof=json.loads((H/'material-proof.json').read_text());lod=json.loads((H/'lod-retained.json').read_text());saved_camera=ed.get_level_viewport_camera_info();oldthrottle=perf.get_editor_property('bThrottleCPUWhenNotForeground');game=level.editor_get_game_view();world=ed.get_editor_world();cv={k:U.SystemLibrary.get_console_variable_int_value(k) for k in ('r.GPUCsvStatsEnabled','r.GPUStatsEnabled')};before=observe();p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());pos=N.local_world(p,[77,196,72]);d=N.local_world(p,[65,224,48])-pos;rot=U.Rotator(pitch=math.degrees(math.atan2(d.z,math.hypot(d.x,d.y))),yaw=math.degrees(math.atan2(d.y,d.x)),roll=0);began=time.perf_counter();dirty=sorted(p.get_path_name() for p in U.EditorLoadingAndSavingUtils.get_dirty_map_packages());state=dict(active=True,run_id=run_id,handle=None,in_tick=False,phase=-1);s['motion']=state;r=dict(result='RUNNING',mode='ROOT_CONTACT1_EDITOR_AB',pid=os.getpid(),scope='Same-camera monoscopic editor A/B. Includes editor overhead; not packaged, VR or 90 Hz acceptance.',events=[],samples=[],original_cvars=cv);state['record']=r
 def cmd(text):U.SystemLibrary.execute_console_command(world,text)
 def live(path):return U.find_object(None,path.replace('/Game/SeaplaneVR/Islands/Island02/LagoonLight_V1Trial/L_Island02LagoonLight01',s['active_map']).replace('.L_Island02LagoonLight01:','.'+s['active_map'].rsplit('/',1)[1]+':'))
 def bindings(root):
  for b in old['bindings']:
   c=live(b['component']);data=proof[b['material']];c.set_material(b['slot'],U.load_asset(data['material'] if root and data['active'] else b['material']))
  for ck,v in lod.items():live(ck).set_lod_distance_scale(v['retained_scale'] if root else v['original_scale'])
 def event(name):r['events'].append(dict(name=name,seconds=time.perf_counter()-began,engine_frame=U.SystemLibrary.get_frame_count()))
 def finish(error=None):
  if not state['active']:return
  state['active']=False
  if state['handle'] is not None:U.unregister_slate_post_tick_callback(state['handle'])
  failures=[]
  try:
   cmd('csvprofile STOP');bindings(True)
   for k,v in cv.items():cmd(f'{k} {v}')
   cmd('csvprofile STARTFILE=');perf.set_editor_property('bThrottleCPUWhenNotForeground',oldthrottle);ed.set_level_viewport_camera_info(*saved_camera);level.editor_set_game_view(game);N.module('make_navigation_scene').C.equal(observe(),before,'A/B restores full root world');assert not U.EditorLoadingAndSavingUtils.get_dirty_content_packages();assert sorted(p.get_path_name() for p in U.EditorLoadingAndSavingUtils.get_dirty_map_packages())==dirty
  except Exception:failures.append(traceback.format_exc())
  r.update(result='ROOT_CONTACT1_EDITOR_AB_RESTORED' if not error and not failures else 'FAIL',error=error,restore_errors=failures,elapsed=time.perf_counter()-began);N.write(out/'result.json',r);state.pop('finish',None)
 state['finish']=finish
 def tick(delta):
  if state['in_tick']:return
  state['in_tick']=True
  try:
   t=time.perf_counter()-began
   if t>45:finish('A/B watchdog');return
   r['samples'].append(dict(seconds=t,delta=delta,engine_frame=U.SystemLibrary.get_frame_count()));level.editor_invalidate_viewports()
   if t>=3 and state['phase']==0:cmd('csvprofile STARTFILE='+run_id+'-baseline');cmd('csvprofile START');state['phase']=1;event('baseline_start')
   elif t>=13 and state['phase']==1:cmd('csvprofile STOP');bindings(True);state['phase']=2;event('baseline_stop_root_warmup')
   elif t>=17 and state['phase']==2:cmd('csvprofile STARTFILE='+run_id+'-root');cmd('csvprofile START');state['phase']=3;event('root_start')
   elif t>=27 and state['phase']==3:event('root_stop');finish()
  except Exception:finish(traceback.format_exc())
  finally:state['in_tick']=False
 try:
  assert s['applied'];bindings(False);perf.set_editor_property('bThrottleCPUWhenNotForeground',False);level.editor_set_game_view(True);ed.set_level_viewport_camera_info(pos,rot)
  for k in cv:cmd(k+' 1')
  state['phase']=0;state['handle']=U.register_slate_post_tick_callback(tick);N.write(out/'result.json',r);return json.dumps(dict(result='RUNNING',receipt=str(out/'result.json')))
 except Exception:finish(traceback.format_exc());raise
