"""Finite comparison of 18 seabed bindings; exact world and control restoration."""
from pathlib import Path
import json,os,time,math,traceback
KEY='_island02_substrate_review_v1'

def bindings(N):
    U=N.U;old=U.load_asset('/Game/SeaplaneVR/Islands/Island02/Lagoon_V1/MI_Island02_Seabed')
    new=U.load_asset('/Game/SeaplaneVR/Islands/Island02/ShoreDetail_V1/MI_ShoreSand');assert old and new
    rows=[]
    for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors():
        if 'island_02' not in [str(t) for t in a.tags]:continue
        for c in a.get_components_by_class(U.StaticMeshComponent):
            if not c.static_mesh:continue
            for i,slot in enumerate(c.static_mesh.get_editor_property('static_materials')):
                if str(slot.get_editor_property('material_slot_name')).lower().endswith('seabed'):
                    assert c.get_material(i)==old;rows.append((c,i))
    assert len(rows)==18
    return rows,old,new

def main(N,mode,run_id):
    U=N.U;root=Path(__file__).parent;q=json.loads((root/'config.json').read_text())
    assert mode in ('COST_START','MOTION_START','STATUS','CANCEL')
    state=getattr(U,KEY,None)
    if mode in ('STATUS','CANCEL'):
        if mode=='CANCEL' and state and state['active']:state['finish']('Explicit cancellation')
        return json.dumps(dict(active=bool(state and state['active']),record=state['record'] if state else None))
    assert not state or not state['active']
    baseline=getattr(U,'_island02_water_boundary_v1');assert baseline['pid']==os.getpid() and not baseline['active']
    V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit')
    def observe():return O.observe(U,V)
    world=N.clean_world();V.C.equal(observe(),baseline['world'],'Retained scene before substrate review');assert N.packages()==baseline['packages']
    controls,old,new=bindings(N)
    editor=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem)
    original=editor.get_level_viewport_camera_info();game=level.editor_get_game_view()
    perf=U.get_default_object(U.load_class(None,'/Script/UnrealEd.EditorPerformanceSettings'));throttle=perf.get_editor_property('bThrottleCPUWhenNotForeground')
    cvars={k:U.SystemLibrary.get_console_variable_string_value(k) for k in ('r.GPUCsvStatsEnabled','r.ScreenPercentage','r.VSyncEditor','t.MaxFPS')};assert all(cvars.values())
    assert U.SystemLibrary.get_console_variable_int_value('foliage.ForceLOD')==-1
    p=json.loads((N.ROOT/q['terrain']).read_text());out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False)
    (out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());N.write(out/'config.json',q)
    motion=mode=='MOTION_START';order=['previous','candidate','candidate','previous']
    views=[q['camera'],json.loads((N.ROOT/'scripts/game/new_island_art_views.json').read_text())['views']['lagoon_overhead']]
    r=dict(result='RUNNING',pid=os.getpid(),mode=mode,scope='Finite flat D3D11 SM5 substrate binding review. Not flight, package or VR acceptance.',helper_sha256=N.sha(Path(__file__)),config_sha256=N.sha(root/'config.json'),stages=[],events=[],restore_errors=[],original_cvars=cvars,bindings=18)
    state=dict(active=True,record=r,handle=None,started=time.perf_counter(),stage=-1,stage_started=0.,last_tick=0.,csv=False,filename=None,in_tick=False);setattr(U,KEY,state)
    def camera(local,target):
        a=N.local_world(p,local);b=N.local_world(p,target);d=b-a
        return a,U.Rotator(pitch=math.degrees(math.atan2(d.z,math.hypot(d.x,d.y))),yaw=math.degrees(math.atan2(d.y,d.x)),roll=0)
    def command(value):
        U.SystemLibrary.execute_console_command(world,value);r['events'].append(dict(command=value,seconds=time.perf_counter()-state['started']))
    def bind(name):
        material=new if name=='candidate' else old
        for c,slot in controls:c.set_material(slot,material);assert c.get_material(slot)==material
    def finish(error=None):
        if not state['active']:return
        state['active']=False
        if state['handle'] is not None:U.unregister_slate_post_tick_callback(state['handle'])
        failures=[]
        try:
            if state['csv']:command('CsvProfile STOP');state['csv']=False
            bind('previous')
            for k,v in cvars.items():command(k+' '+v);assert U.SystemLibrary.get_console_variable_string_value(k)==v
            perf.set_editor_property('bThrottleCPUWhenNotForeground',throttle);editor.set_level_viewport_camera_info(*original);level.editor_set_game_view(game)
            actual=editor.get_level_viewport_camera_info()
            V.C.equal([N.xyz(actual[0]),[actual[1].pitch,actual[1].yaw,actual[1].roll]],[N.xyz(original[0]),[original[1].pitch,original[1].yaw,original[1].roll]],'Review restores exact camera')
            assert level.editor_get_game_view()==game and perf.get_editor_property('bThrottleCPUWhenNotForeground')==throttle
            V.C.equal(observe(),baseline['world'],'Review restores exact retained world');assert N.packages()==baseline['packages'];N.clean_world()
        except Exception:failures.append(traceback.format_exc())
        r.update(result='SUBSTRATE_REVIEW_PASS' if not error and not failures else 'FAIL',error=error,restore_errors=failures,elapsed_seconds=time.perf_counter()-state['started']);N.write(out/'result.json',r)
    state['finish']=finish
    try:
        perf.set_editor_property('bThrottleCPUWhenNotForeground',False);level.editor_set_game_view(True)
        for k,v in {'r.GPUCsvStatsEnabled':'1','r.ScreenPercentage':'100','r.VSyncEditor':'0','t.MaxFPS':'0'}.items():command(k+' '+v)
        if motion:bind('candidate')
        def tick(delta):
            if state['in_tick']:return
            state['in_tick']=True
            try:
                now=time.perf_counter()-state['started']
                if now>115:finish('115 second watchdog');return
                if motion:
                    if now>39:finish();return
                    fraction=min(1.,max(0.,(now-4)/30));local=[12-24*fraction,234,2.7]
                    editor.set_level_viewport_camera_info(*camera(local,[0,219,.3]));level.editor_invalidate_viewports()
                else:
                    complete=False
                    if state['csv']:
                        file=N.ROOT/'unreal/SeaplaneVR/Saved/Profiling/CSV'/state['filename']
                        if file.exists() and file.stat().st_size:
                            try:
                                with file.open('rb') as f:f.seek(max(0,file.stat().st_size-65536));lines=f.read().splitlines()
                                complete=bool(lines and lines[-1].startswith(b'[HasHeaderRowAtEnd],1,'))
                            except PermissionError:pass  # UE still owns the writer; bounded watchdog remains active.
                    if state['stage']<0 or complete:
                        state['csv']=False;state['stage']+=1
                        if state['stage']==8:finish();return
                        index=state['stage'];bind(order[index%4]);state['stage_started']=now;state['filename']=run_id+'-'+str(index)+'.csv'
                        assert not (N.ROOT/'unreal/SeaplaneVR/Saved/Profiling/CSV'/state['filename']).exists()
                        command('CsvProfile STARTFILE='+state['filename']);r['stages'].append(dict(material=order[index%4],view='boundary' if index<4 else 'overhead',file=state['filename']))
                    if not state['csv'] and now-state['last_tick']>.5:state['stage_started']=now
                    state['last_tick']=now
                    if not state['csv'] and now-state['stage_started']>=4:command('CsvProfile FRAMES=240');state['csv']=True
                    view=views[state['stage']//4];editor.set_level_viewport_camera_info(*camera(view['position'],view['target']))
            except Exception:finish(traceback.format_exc())
            finally:state['in_tick']=False
        state['handle']=U.register_slate_post_tick_callback(tick);N.write(out/'result.json',r)
        return json.dumps(dict(result='RUNNING',receipt=str(out/'result.json')))
    except Exception:finish(traceback.format_exc());raise
