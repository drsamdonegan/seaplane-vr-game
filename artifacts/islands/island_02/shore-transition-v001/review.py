"""Finite native camera/material cost comparison; restore every owned editor control."""
from pathlib import Path
import json,os,time,math,traceback
KEY='_island02_shore_transition_review_v1'

def main(N,mode,run_id):
    U=N.U;root=Path(__file__).parent;q=dict(close_view=dict(position=[18,175,2],target=[55,169,6]))
    assert mode in ('MOTION_START','MOTION_STATUS','MOTION_CANCEL','COST_START','COST_AERIAL','COST_STATUS','COST_CANCEL')
    if not mode.endswith('START') and mode!='COST_AERIAL':
        state=getattr(U,KEY,None);assert state and state['out'].name==run_id
        if mode.endswith('CANCEL') and state['active']:state['finish']('Explicit cancellation')
        return json.dumps(dict(active=state['active'],result=state['record']['result'],receipt=str(state['out']/'result.json')))
    assert not getattr(U,KEY,{}).get('active')
    trial=getattr(U,'_island02_shore_transition_v1');assert trial['pid']==os.getpid() and trial.get('after') and not trial.get('hidden')
    V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit')
    def observe():return O.observe(U,V)
    V.C.equal(observe(),trial['after'],'Owned shore preview before review');packages=N.packages();assert packages==getattr(U,'_island02_shore_cap_v2')['packages']
    dirty=sorted(O.dirty_package_names(U));assert set(dirty)<={N.MAP}
    world=N.clean_world(False);editor=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem)
    original=editor.get_level_viewport_camera_info();game_view=level.editor_get_game_view()
    perf=U.get_default_object(U.load_class(None,'/Script/UnrealEd.EditorPerformanceSettings'));throttle=perf.get_editor_property('bThrottleCPUWhenNotForeground')
    names=['r.GPUCsvStatsEnabled','r.ScreenPercentage','r.VSyncEditor','t.MaxFPS']
    cvars={name:U.SystemLibrary.get_console_variable_string_value(name) for name in names};assert all(cvars.values())
    assert U.SystemLibrary.get_console_variable_int_value('foliage.ForceLOD')==-1
    p=json.loads((N.ROOT/'artifacts/islands/island_02/massing-v031/runtime-config.json').read_text())
    controls=[(U.load_object(None,row['component']),row['slot'],U.load_asset(row['old']),U.load_asset('/Game/SeaplaneVR/Islands/Island02/ShoreTransition_V1/MI_'+row['kind'])) for row in trial['rows']]
    assert len(controls)==6 and all(old and new for c,slot,old,new in controls)
    if mode=='COST_AERIAL':q['close_view']=dict(position=[110,40,150],target=[0,160,22])
    out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False)
    motion=mode.startswith('MOTION');order=['candidate','previous','previous','candidate','candidate','previous']
    (out/'executed-review.py').write_bytes(Path(__file__).read_bytes())
    r=dict(result='RUNNING',pid=os.getpid(),mode=mode,scope='Sparse moving mono editor views or flat D3D11 SM5 comparison of six material bindings. Qualified geometry and matching depth remain constant. Not flight, package or VR acceptance.',helper_sha256=N.sha(Path(__file__)),prepared_sha256=N.sha(root/'prepared.json'),frames=[],stages=[],events=[],restore_errors=[],bindings=6,original_cvars=cvars,view=q['close_view'])
    state=dict(active=True,out=out,record=r,handle=None,started=time.perf_counter(),stage=-1,stage_started=0.,last_tick=0.,csv=False,filename=None,in_tick=False,last_capture=-10.,pending=None);setattr(U,KEY,state)
    def camera(local,target):
        a=N.local_world(p,local);b=N.local_world(p,target);dx,dy,dz=b.x-a.x,b.y-a.y,b.z-a.z
        return a,U.Rotator(pitch=math.degrees(math.atan2(dz,math.hypot(dx,dy))),yaw=math.degrees(math.atan2(dy,dx)),roll=0)
    def command(value):
        U.SystemLibrary.execute_console_command(world,value);r['events'].append(dict(command=value,seconds=time.perf_counter()-state['started']))
    def bind(name):
        for c,slot,old,new in controls:
            mat=new if name=='candidate' else old;c.set_material(slot,mat);assert c.get_material(slot)==mat
        V.C.equal(observe(),trial['after'] if name=='candidate' else trial['before'],'Exact controlled material world '+name)
    def ready(path):
        if path is None:return True
        if not path.exists():return False
        with path.open('rb') as f:
            if path.stat().st_size<12:return False
            f.seek(-12,2);return f.read()==b'\x00\x00\x00\x00IEND\xaeB`\x82'
    def finish(error=None):
        if not state['active']:return
        state['active']=False
        if state['handle'] is not None:U.unregister_slate_post_tick_callback(state['handle'])
        failures=[]
        try:
            if state['csv']:command('CsvProfile STOP');state['csv']=False
            if not motion:bind('candidate')
            for name,value in cvars.items():command(name+' '+value);assert U.SystemLibrary.get_console_variable_string_value(name)==value
            perf.set_editor_property('bThrottleCPUWhenNotForeground',throttle);editor.set_level_viewport_camera_info(*original);level.editor_set_game_view(game_view)
            actual=editor.get_level_viewport_camera_info()
            V.C.equal([[actual[0].x,actual[0].y,actual[0].z],[actual[1].pitch,actual[1].yaw,actual[1].roll]],[[original[0].x,original[0].y,original[0].z],[original[1].pitch,original[1].yaw,original[1].roll]],'Restore camera')
            assert level.editor_get_game_view()==game_view and perf.get_editor_property('bThrottleCPUWhenNotForeground')==throttle
            V.C.equal(observe(),trial['after'],'Exact shore world after review');assert N.packages()==packages and sorted(O.dirty_package_names(U))==dirty
        except Exception:failures.append(traceback.format_exc())
        r.update(result='SHORE_REVIEW_PASS' if not error and not failures else 'FAIL',error=error,restore_errors=failures,elapsed_seconds=time.perf_counter()-state['started'])
        N.write(out/'result.json',r)
    state['finish']=finish
    try:
        perf.set_editor_property('bThrottleCPUWhenNotForeground',False);level.editor_set_game_view(True)
        for name,value in {'r.GPUCsvStatsEnabled':'1','r.ScreenPercentage':'100','r.VSyncEditor':'0','t.MaxFPS':'0'}.items():command(name+' '+value)
        def tick(delta):
            if state['in_tick']:return
            state['in_tick']=True
            try:
                now=time.perf_counter()-state['started']
                if now>115:finish('115 second watchdog');return
                if motion:
                    if now>29 and ready(state['pending']):finish();return
                    fraction=min(1.,max(0.,(now-3)/24));local=[18,155+40*fraction,2.4];target=[55,169,3.5]
                    editor.set_level_viewport_camera_info(*camera(local,target));level.editor_invalidate_viewports()
                    if now>=3 and now-state['last_capture']>=.8 and ready(state['pending']):
                        path=out/('frame-%03d.png'%len(r['frames']));U.AutomationLibrary.take_high_res_screenshot(1280,900,str(path));state['pending']=path;state['last_capture']=now
                        r['frames'].append(dict(file=path.name,seconds=now,local_camera=local,target=target))
                else:
                    complete=False
                    if state['csv']:
                        file=N.ROOT/'unreal/SeaplaneVR/Saved/Profiling/CSV'/state['filename']
                        if file.exists() and file.stat().st_size:
                            try:
                                with file.open('rb') as f:f.seek(max(0,file.stat().st_size-65536));lines=f.read().splitlines()
                                complete=bool(lines and lines[-1].startswith(b'[HasHeaderRowAtEnd],1,'))
                            except PermissionError:pass
                    if state['stage']<0 or complete:
                        state['csv']=False;state['stage']+=1
                        if state['stage']==len(order):finish();return
                        state['stage_started']=now;bind(order[state['stage']]);state['filename']=run_id+'-'+str(state['stage'])+'.csv'
                        assert not (N.ROOT/'unreal/SeaplaneVR/Saved/Profiling/CSV'/state['filename']).exists()
                        command('CsvProfile STARTFILE='+state['filename']);r['stages'].append(dict(material=order[state['stage']],file=state['filename']))
                    if not state['csv'] and now-state['last_tick']>.5:state['stage_started']=now
                    state['last_tick']=now
                    if not state['csv'] and now-state['stage_started']>=4:command('CsvProfile FRAMES=240');state['csv']=True
                    editor.set_level_viewport_camera_info(*camera(q['close_view']['position'],q['close_view']['target']));level.editor_invalidate_viewports()
            except Exception:finish(traceback.format_exc())
            finally:state['in_tick']=False
        state['handle']=U.register_slate_post_tick_callback(tick);N.write(out/'result.json',r)
    except Exception:finish(traceback.format_exc());raise
    return json.dumps(dict(result=r['result'],receipt=str(out/'result.json'),pid=os.getpid()))
