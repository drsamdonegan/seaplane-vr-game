"""Finite paired mono GPU measurements of the exact C-L1 fallback, restoring its preview."""
from pathlib import Path
import importlib.util, json, os, re, time, traceback
import unreal as U

ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('_fallback_cost_binding',ROOT/'scripts/game/lighting_bake_fallback.py')
B=importlib.util.module_from_spec(spec);spec.loader.exec_module(B)
A,S,N,O,F=B.A,B.S,B.N,B.O,B.F
KEY='_seaplane_fallback_cost'


def camera_row(value):
    p,r=value;return dict(location_cm=[p.x,p.y,p.z],rotation_deg=[r.pitch,r.yaw,r.roll])


def main(view_name,run_id):
    S.require(view_name in ['beach','aerial'] and re.fullmatch('bake-fallback-cost-'+view_name+'-[0-9]+',run_id),'Bounded held-view lighting cost')
    S.require(not getattr(U,KEY,{}).get('active'),'Previous fallback timing is active')
    p=S.read(B.STATE);S.require(p['stage']=='PREVIEW','Measure the unsaved fallback preview')
    out=ROOT/'gates/mcp'/run_id;S.require(not out.exists(),'Fresh cost evidence');out.mkdir(parents=True)
    world=N.world(U);level=U.get_editor_subsystem(U.LevelEditorSubsystem)
    S.require(world.get_outermost().get_path_name()==S.MAP and not level.is_in_play_in_editor(),'Production editor without PIE')
    before=O.observe(U,N);rig=B.inspect();dirty_before=O.dirty_package_names(U);packages=A.packages()
    S.require(packages==p['packages'] and dirty_before==[S.MAP],'Only the fallback preview may be dirty')
    F.world_file(out/'world-before.json.gz',before)
    editor=U.get_editor_subsystem(U.UnrealEditorSubsystem);original=editor.get_level_viewport_camera_info()
    perf=U.get_default_object(U.load_class(None,'/Script/UnrealEd.EditorPerformanceSettings'));throttle=perf.get_editor_property('bThrottleCPUWhenNotForeground')
    cvars={name:U.SystemLibrary.get_console_variable_string_value(name) for name in ['r.GPUCsvStatsEnabled','r.ScreenPercentage','r.VSyncEditor','t.MaxFPS']};S.require(all(cvars.values()),'Known reversible measurement CVars')
    view=next(v for v in S.read(ROOT/'gates/lightmap-allocation/sector-views.json')['views'] if v['name']==view_name)['arguments']['captureTransform']
    pos,rot=view['location'],view['rotation'];camera=(U.Vector(pos['x'],pos['y'],pos['z']),U.Rotator(pitch=rot['pitch'],yaw=rot['yaw'],roll=rot['roll']))
    order=['candidate','previous','previous','candidate','candidate','previous']
    r=dict(result='RUNNING',pid=os.getpid(),view=view_name,scope='Stationary pre-bake rig versus documented movable sun/sky fallback, same intensities, directions, effective cascade distance and geometry; mono RTX3070 D3D11 SM5 editor, not PSVR2 acceptance.',warmup_seconds=4,capture_frames=240,control_order=order,original_camera=camera_row(original),original_game_view=bool(level.editor_get_game_view()),original_cvars=cvars,stages=[],events=[],samples=[],AAA_accepted=False)
    state=dict(active=True,out=out,receipt=r,handle=None,started=time.perf_counter(),stage=-1,stage_started=0.,last_tick=0.,csv=False,filename=None,in_tick=False);setattr(U,KEY,state)

    def command(text):
        U.SystemLibrary.execute_console_command(world,text);r['events'].append(dict(command=text,seconds=time.perf_counter()-state['started']))

    def binding(name):
        sun,sky=B.lights();candidate=name=='candidate'
        sun.set_editor_property('dynamic_shadow_distance_movable_light',p['original']['stationary_shadow_distance'] if candidate else p['original']['movable_shadow_distance'])
        mobility=U.ComponentMobility.MOVABLE if candidate else U.ComponentMobility.STATIONARY
        sun.set_mobility(mobility);sky.set_mobility(mobility);sky.recapture_sky()

    def finish(error=None):
        if not state['active']:return
        state['active']=False
        if state['handle'] is not None:U.unregister_slate_post_tick_callback(state['handle'])
        failures=[]
        try:
            if state['csv']:command('CsvProfile STOP');state['csv']=False
            binding('candidate')
        except Exception as e:failures.append(str(e))
        for name,value in cvars.items():
            try:command(name+' '+value);S.require(U.SystemLibrary.get_console_variable_string_value(name)==value,'Restore CVar '+name)
            except Exception as e:failures.append(str(e))
        try:
            perf.set_editor_property('bThrottleCPUWhenNotForeground',throttle);editor.set_level_viewport_camera_info(*original);level.editor_set_game_view(r['original_game_view'])
            N.C.equal(camera_row(editor.get_level_viewport_camera_info()),r['original_camera'],'Restore camera')
            S.compare_world(O.observe(U,N),before,N.C);N.C.equal(B.inspect(),rig,'Restore exact fallback rig')
            S.require(O.dirty_package_names(U)==dirty_before and A.packages()==packages,'Preserve saved packages and unsaved fallback')
            F.world_file(out/'world-after.json.gz',O.observe(U,N))
        except Exception as e:failures.append(str(e))
        r.update(result='LIGHTING_FALLBACK_COST_PASS' if not error and not failures else 'FAIL',error=error,restore_errors=failures,elapsed_seconds=time.perf_counter()-state['started']);F.write(out/'result.json',r)

    state['finish']=finish
    try:
        perf.set_editor_property('bThrottleCPUWhenNotForeground',False);level.editor_set_game_view(True)
        for name,value in {'r.GPUCsvStatsEnabled':'1','r.ScreenPercentage':'100','r.VSyncEditor':'0','t.MaxFPS':'0'}.items():command(name+' '+value)
        def tick(delta):
            if state['in_tick']:return
            state['in_tick']=True
            try:
                now=time.perf_counter()-state['started']
                if now>120:finish('120 second watchdog');return
                complete=False
                if state['csv']:
                    file=ROOT/'unreal/SeaplaneVR/Saved/Profiling/CSV'/state['filename']
                    if file.exists() and file.stat().st_size:
                        try:
                            with file.open('rb') as stream:stream.seek(max(0,file.stat().st_size-65536));lines=stream.read().splitlines()
                            complete=bool(lines and lines[-1].startswith(b'[HasHeaderRowAtEnd],1,'))
                        except PermissionError:pass
                if state['stage']<0 or complete:
                    state['csv']=False;state['stage']+=1
                    if state['stage']==len(order):finish();return
                    state['stage_started']=now;name=order[state['stage']];binding(name);filename=run_id+'-'+str(state['stage'])+'.csv';state['filename']=filename
                    S.require(not (ROOT/'unreal/SeaplaneVR/Saved/Profiling/CSV'/filename).exists(),'Fresh CSV filename');command('CsvProfile STARTFILE='+filename)
                    r['stages'].append(dict(stage=state['stage'],material=name,file=filename,seconds=now))
                if not state['csv'] and now-state['last_tick']>.5:state['stage_started']=now
                state['last_tick']=now
                if not state['csv'] and now-state['stage_started']>=4:command('CsvProfile FRAMES=240');state['csv']=True
                editor.set_level_viewport_camera_info(*camera);level.editor_invalidate_viewports();N.C.equal(camera_row(editor.get_level_viewport_camera_info()),camera_row(camera),'Held camera')
                r['samples'].append(dict(seconds=now,delta_seconds=delta,stage=state['stage'],engine_frame=U.SystemLibrary.get_frame_count()))
            except Exception:finish(traceback.format_exc())
            finally:state['in_tick']=False
        state['handle']=U.register_slate_post_tick_callback(tick);F.write(out/'result.json',r)
    except Exception:finish(traceback.format_exc());raise
    return json.dumps(dict(result=r['result'],receipt=str(out/'result.json'),pid=r['pid']))
