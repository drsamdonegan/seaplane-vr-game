"""Finite ABBA editor timing; no screenshots or dropped frames during profiles."""
from pathlib import Path
import json,time,math,traceback,os
H=Path(__file__).parent
def start(N,s,out,run_id,observe):
 U=N.U;ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);world=ed.get_editor_world();perf=U.get_default_object(U.load_class(None,'/Script/UnrealEd.EditorPerformanceSettings'))
 original_camera=ed.get_level_viewport_camera_info();old_game=level.editor_get_game_view();old_throttle=perf.get_editor_property('bThrottleCPUWhenNotForeground');actor=next(a for a in s['before']['actors'].values() if a['label']=='Island02_Continuous69_Diagnostic');cp=next(k for k,c in actor['components'].items() if c.get('mesh'));c=U.find_object(None,cp);original_materials={slot:c.get_material(slot) for slot in (1,3)}
 oldvars={k:U.SystemLibrary.get_console_variable_string_value(k) for k in ['r.GPUCsvStatsEnabled','r.ScreenPercentage','r.VSyncEditor','t.MaxFPS','csv.Benchmark']};assert all(v is not None for v in oldvars.values())
 old_dirty=sorted(p.get_path_name() for p in U.EditorLoadingAndSavingUtils.get_dirty_map_packages());assert not U.EditorLoadingAndSavingUtils.get_dirty_content_packages()
 cfg=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());views=json.loads((H/'views.json').read_text());q=json.loads((H/'ShallowBlend01.json').read_text())
 materials={'original':original_materials[1],'candidate':U.load_asset(q['material'])};assert original_materials[1]==original_materials[3]
 order=[(v,m) for v in ['shore_float','bank_overhead'] for m in ['original','candidate','candidate','original']]
 r=dict(result='RUNNING',mode='LOCAL_SHALLOW_BLEND_ABBA',pid=os.getpid(),scope='Native monoscopic D3D11SM5 editor ABBA per camera; no screenshots during profiles. Not packaged or headset timing.',capture_frames=240,warmup_seconds=3,stages=[],original_cvars=oldvars,original_throttle=old_throttle,original_game_view=old_game)
 state=dict(active=True,record=r,run_id=run_id,handle=None,in_tick=False,started=time.perf_counter(),stage=-1,capturing=False,stage_start=0,last_tick=0,camera=None);s['cost']=state
 def command(v):U.SystemLibrary.execute_console_command(world,v)
 def finish(error=None):
  if not state['active']:return
  state['active']=False
  if state['handle'] is not None:U.unregister_slate_post_tick_callback(state['handle']);state['handle']=None
  failures=[]
  try:
   if state['capturing']:command('csvprofile STOP')
   for slot,material in original_materials.items():c.set_material(slot,material)
   for k,v in oldvars.items():command(k+' '+v);assert U.SystemLibrary.get_console_variable_string_value(k)==v,k
   perf.set_editor_property('bThrottleCPUWhenNotForeground',old_throttle);ed.set_level_viewport_camera_info(*original_camera);level.editor_set_game_view(old_game)
   N.module('make_navigation_scene').C.equal(observe(),s['after'],'Complete625world restored after beach ABBA')
   actual=ed.get_level_viewport_camera_info();assert N.xyz(actual[0])==N.xyz(original_camera[0]);assert [actual[1].pitch,actual[1].yaw,actual[1].roll]==[original_camera[1].pitch,original_camera[1].yaw,original_camera[1].roll]
   assert not U.EditorLoadingAndSavingUtils.get_dirty_content_packages();assert sorted(p.get_path_name() for p in U.EditorLoadingAndSavingUtils.get_dirty_map_packages())==old_dirty
  except Exception:failures.append(traceback.format_exc())
  r.update(result='SHALLOW_BLEND_ABBA_RESTORED' if not error and not failures else 'FAIL',error=error,restore_errors=failures,elapsed_seconds=time.perf_counter()-state['started']);N.write(out/'result.json',r);state.pop('finish',None)
 state['finish']=finish
 def tick(delta):
  if state['in_tick']:return
  state['in_tick']=True
  try:
   now=time.perf_counter()-state['started']
   if now>240:finish('240second owned watchdog');return
   complete=False
   if state['capturing']:
    f=N.ROOT/'unreal/SeaplaneVR/Saved/Profiling/CSV'/r['stages'][-1]['file']
    if f.exists() and f.stat().st_size:
     try:
      with f.open('rb') as stream:stream.seek(max(0,f.stat().st_size-65536));last=stream.read().splitlines()
      complete=bool(last and last[-1].startswith(b'[HasHeaderRowAtEnd],1,'))
     except PermissionError:pass
   if state['stage']<0 or complete:
    state['capturing']=False;state['stage']+=1
    if state['stage']==len(order):finish();return
    name,mat=order[state['stage']];v=views[name];pos=N.local_world(cfg,v['position']);d=N.local_world(cfg,v['target'])-pos;rot=U.Rotator(pitch=math.degrees(math.atan2(d.z,math.hypot(d.x,d.y))),yaw=math.degrees(math.atan2(d.y,d.x)),roll=0);state['camera']=(pos,rot)
    for slot in (1,3):c.set_material(slot,materials[mat]);assert c.get_material(slot)==materials[mat]
    filename=run_id+'-'+str(state['stage'])+'.csv';assert not (N.ROOT/'unreal/SeaplaneVR/Saved/Profiling/CSV'/filename).exists()
    r['stages'].append(dict(index=state['stage'],view=name,material=mat,file=filename,position_cm=N.xyz(pos),rotation_deg=[rot.pitch,rot.yaw,rot.roll],seconds=now));state['stage_start']=now;command('csvprofile STARTFILE='+filename)
   if not state['capturing'] and now-state['last_tick']>.5:state['stage_start']=now
   state['last_tick']=now
   ed.set_level_viewport_camera_info(*state['camera']);level.editor_invalidate_viewports()
   if not state['capturing'] and now-state['stage_start']>=3:
    assert U.SystemLibrary.get_console_variable_string_value('csv.Benchmark') in ('false','0');command('csvprofile FRAMES=240');state['capturing']=True
  except Exception:finish(traceback.format_exc())
  finally:state['in_tick']=False
 try:
  assert U.AutomationLibrary.get_editor_active_viewport_view_mode()==U.ViewModeIndex.VMI_LIT
  perf.set_editor_property('bThrottleCPUWhenNotForeground',False);level.editor_set_game_view(True)
  for k,v in {'r.GPUCsvStatsEnabled':'1','r.ScreenPercentage':'100','r.VSyncEditor':'0','t.MaxFPS':'0','csv.Benchmark':'0'}.items():command(k+' '+v)
  state['handle']=U.register_slate_post_tick_callback(tick);N.write(out/'result.json',r)
  return json.dumps(dict(result='RUNNING',receipt=str(out/'result.json'),pid=os.getpid()))
 except Exception:finish(traceback.format_exc());raise
