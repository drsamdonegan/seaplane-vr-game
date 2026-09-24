"""Finite camera movement, with exact scene/camera/settings restoration and no asset edits."""
from pathlib import Path
import time,math,json,traceback,os,runpy,re
H=Path(__file__).parent
def norm(v):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(v)))
def start(N,s,out,run_id,observe):
    U=N.U;editor=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);perf=U.get_default_object(U.load_class(None,'/Script/UnrealEd.EditorPerformanceSettings'))
    original=editor.get_level_viewport_camera_info();old_game=level.editor_get_game_view();old_throttle=perf.get_editor_property('bThrottleCPUWhenNotForeground');p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());cfg=s['review_config'];duration=cfg['moving_seconds'];first=cfg.get('first');last=cfg.get('last');aim=N.local_world(p,cfg['aim']);started=time.perf_counter()
    def position(f):
        if 'orbit' in cfg:
            o=cfg['orbit'];theta=math.radians(o['start_degrees']+o['sweep_degrees']*f);v=[o['center'][0]+o['radius']*math.cos(theta),o['center'][1]+o['radius']*math.sin(theta),o['height']];return N.local_world(p,v)
        return N.local_world(p,first)+(N.local_world(p,last)-N.local_world(p,first))*f
    a=position(0);d=aim-a;rotation=U.Rotator(pitch=math.degrees(math.atan2(d.z,math.hypot(d.x,d.y))),yaw=math.degrees(math.atan2(d.y,d.x)),roll=0)
    r=dict(result='RUNNING',pid=os.getpid(),mode='REFLECTION_FILTER_EDITOR_CAMERA_MOTION',map=editor.get_editor_world().get_outermost().get_path_name(),scope='Actual monoscopic editor camera movement; no aircraft, physics, gameplay, stereo or performance acceptance.',start_local_m=first,end_local_m=last,warmup_seconds=3,moving_seconds=duration,review=s['review_name'],config=cfg,end_hold_seconds=2,samples=[],original_camera=dict(position=N.xyz(original[0]),rotation=[original[1].pitch,original[1].yaw,original[1].roll]),original_game_view=old_game,original_throttle=old_throttle)
    original_dirty=sorted(p.get_path_name() for p in U.EditorLoadingAndSavingUtils.get_dirty_map_packages())
    state=dict(active=True,run_id=run_id,handle=None,record=r,in_tick=False);s['motion']=state
    def finish(error=None):
        if not state['active']:return
        state['active']=False
        if state['handle'] is not None:U.unregister_slate_post_tick_callback(state['handle']);state['handle']=None
        failures=[]
        try:
            perf.set_editor_property('bThrottleCPUWhenNotForeground',old_throttle);editor.set_level_viewport_camera_info(*original);level.editor_set_game_view(old_game)
            actual=editor.get_level_viewport_camera_info();assert N.xyz(actual[0])==N.xyz(original[0]);assert [actual[1].pitch,actual[1].yaw,actual[1].roll]==[original[1].pitch,original[1].yaw,original[1].roll]
            N.module('make_navigation_scene').C.equal(norm(observe()),norm(s['after']),'Full world restored after reflection camera motion')
            assert not U.EditorLoadingAndSavingUtils.get_dirty_content_packages() and sorted(p.get_path_name() for p in U.EditorLoadingAndSavingUtils.get_dirty_map_packages())==original_dirty
            if s.get('sun_before'):N.module('make_navigation_scene').C.equal(runpy.run_path(str(H.with_name('lagoon-water-v001')/'caustic-study.py'))['light_state'](U,s['sun_component']),s['sun_before'],'Exact light binding after motion')
        except Exception:failures.append(traceback.format_exc())
        r.update(result='REFLECTION_FILTER_MOTION_RESTORED' if not error and not failures else 'FAIL',error=error,restore_errors=failures,elapsed_seconds=time.perf_counter()-started);N.write(out/'result.json',r);state.pop('finish',None)
    state['finish']=finish
    def tick(delta):
        if state['in_tick']:return
        state['in_tick']=True
        try:
            t=time.perf_counter()-started
            if t>duration+20:finish('Duration plus 20-second watchdog');return
            if t>=duration+5:finish();return
            f=min(1.,max(0.,(t-3)/duration));pos=position(f);direction=aim-pos;look=U.Rotator(pitch=math.degrees(math.atan2(direction.z,math.hypot(direction.x,direction.y))),yaw=math.degrees(math.atan2(direction.y,direction.x)),roll=0);editor.set_level_viewport_camera_info(pos,look);level.editor_invalidate_viewports();r['samples'].append(dict(seconds=t,engine_frame=U.SystemLibrary.get_frame_count(),position_cm=N.xyz(pos),fraction=f,delta_seconds=delta))
        except Exception:finish(traceback.format_exc())
        finally:state['in_tick']=False
    try:
        assert U.AutomationLibrary.get_editor_active_viewport_view_mode()==U.ViewModeIndex.VMI_LIT
        perf.set_editor_property('bThrottleCPUWhenNotForeground',False);level.editor_set_game_view(True);editor.set_level_viewport_camera_info(a,rotation);state['handle']=U.register_slate_post_tick_callback(tick);N.write(out/'result.json',r)
        return json.dumps(dict(result='RUNNING',pid=os.getpid(),receipt=str(out/'result.json')))
    except Exception:finish(traceback.format_exc());raise
