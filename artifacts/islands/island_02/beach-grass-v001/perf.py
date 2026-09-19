"""ABAB material comparison in one unchanged scene, camera and viewport."""
from pathlib import Path
import time,json,math,traceback,copy
H=Path(__file__).parent
def start(N,s,out,run_id,observe):
 U=N.U;ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);settings=U.get_default_object(U.load_class(None,'/Script/UnrealEd.EditorPerformanceSettings'));oldthrottle=settings.get_editor_property('bThrottleCPUWhenNotForeground');camera=ed.get_level_viewport_camera_info();game=level.editor_get_game_view();before=observe();dirty=sorted(p.get_path_name() for p in U.EditorLoadingAndSavingUtils.get_dirty_map_packages());cv={k:U.SystemLibrary.get_console_variable_int_value(k) for k in ('r.GPUCsvStatsEnabled','r.GPUStatsEnabled')};facts=json.loads((H/'inspection.json').read_text())['rows'];config=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());view=dict(position=[-22,228,3.0],target=[-25,232,1.5]);pos=N.local_world(config,view['position']);d=N.local_world(config,view['target'])-pos;rot=U.Rotator(pitch=math.degrees(math.atan2(d.z,math.hypot(d.x,d.y))),yaw=math.degrees(math.atan2(d.y,d.x)),roll=0);started=time.perf_counter();state=dict(active=True,handle=None,index=0,phase='warmup',in_tick=False,run_id=run_id,phase_started=started);s['motion']=state
 r=dict(result='RUNNING',scope='Four alternating 600-frame material captures at the same beach close camera in the same monoscopic editor. No screenshots during measurement. Not packaged/VR or statistical acceptance.',camera=view,baseline='Original triple-enlarged beach grass',candidate='Lower broader BeachGrass01 proportions',bindings=283,phases=[]);state['record']=r
 def select(candidate):
  world=s['after'] if candidate else s['before']
  for row in facts:
   c=U.find_object(None,row['component']);target=world['actors'][row['actor']]['components'][row['component']]['instance_local_transforms']
   for item in row['beach']:
    i=item['index'];v=target[i];t=c.get_instance_transform(i,False);t.translation=U.Vector(*v[:3]);t.scale3d=U.Vector(*v[7:]);assert c.update_instance_transform(i,t,False,True,True)
 def selection_proof():
  world=s['after'] if state['index']%2==1 else s['before'];count=0
  for row in facts:
   c=U.find_object(None,row['component']);target=world['actors'][row['actor']]['components'][row['component']]['instance_local_transforms']
   for item in row['beach']:
    i=item['index'];got=N.module('place_foliage_rollout').observed_pose(c.get_instance_transform(i,False));assert got[:3]==target[i][:3] and max(abs(a-b) for a,b in zip(got[3:],target[i][3:]))<1e-12;count+=1
  assert count==283;return dict(beach_instances=count,canopy_untouched=4606)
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
   roundtrip=[]
   for row in facts:
    a=actual['actors'][row['actor']]['components'][row['component']];b=expected['actors'][row['actor']]['components'][row['component']]
    for item in row['beach']:
     i=item['index'];x=a['instance_local_transforms'][i];y=b['instance_local_transforms'][i];err=max(abs(v-w) for v,w in zip(x[3:],y[3:]));assert x[:3]==y[:3] and err<1e-12;roundtrip.append(err);b['instance_local_transforms'][i]=x
    b['instance_transforms_sha256']=N.module('make_navigation_scene').C.digest(b['instance_local_transforms'])
   r['max_owned_transform_roundtrip_error']=max(roundtrip);N.module('make_navigation_scene').C.equal(actual,expected,'All other world fields exact; owned transform decomposition error below1e-12');s['after']=expected;assert not U.EditorLoadingAndSavingUtils.get_dirty_content_packages();assert sorted(p.get_path_name() for p in U.EditorLoadingAndSavingUtils.get_dirty_map_packages())==dirty
  except Exception:failures.append(traceback.format_exc())
  r.update(result='BEACH_GRASS1_ABAB_RESTORED' if not error and not failures else 'FAIL',error=error,restore_errors=failures,seconds=time.perf_counter()-started);N.write(out/'result.json',r);state.pop('finish',None)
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
