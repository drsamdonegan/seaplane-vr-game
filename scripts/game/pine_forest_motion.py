"""Reversible editor-only forest motion/cost diagnosis via serial Unreal MCP."""
from pathlib import Path
import importlib.util
import json
import math
import os
import re
import time
import traceback
import unreal as U

ROOT = Path(__file__).resolve().parents[2]


def module(name, file):
    spec = importlib.util.spec_from_file_location(name, ROOT/'scripts/game'/file)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


F = module('_motion_forest', 'pine_forest_trial.py')
S, N, O = F.S, F.N, F.O
KEY = '_seaplane_pine_motion_state'
TARGET = [12300.0, -19400.0, 4600.0]
AXIS = [-2800.0, 4900.0, 400.0]
LENGTH = math.sqrt(sum(x*x for x in AXIS))


def camera(distance_m):
    xyz = [t+a/LENGTH*distance_m*100 for t,a in zip(TARGET,AXIS)]
    delta = [t-x for t,x in zip(TARGET,xyz)]
    rot = U.Rotator(pitch=math.degrees(math.atan2(delta[2],math.hypot(*delta[:2]))),
        yaw=math.degrees(math.atan2(delta[1],delta[0])),roll=0)
    return U.Vector(*xyz),rot


def camera_row(value):
    p,r = value
    return dict(location_cm=[p.x,p.y,p.z],rotation_deg=[r.pitch,r.yaw,r.roll])


def start(mode, run_id, out, r, world, level, allowed_dirty_packages=()):
    """Finite Slate task. No Content, component visibility, binding or pose edits."""
    S.require(not getattr(U,KEY,{}).get('active'), 'A native camera task already runs')
    original_dirty=O.dirty_package_names(U)
    S.require(set(original_dirty)==set(allowed_dirty_packages),'Diagnostic dirty-package scope differs')
    editor = U.get_editor_subsystem(U.UnrealEditorSubsystem)
    original = editor.get_level_viewport_camera_info()
    S.require(original, 'Native editor camera required')
    perf_class = U.load_class(None,'/Script/UnrealEd.EditorPerformanceSettings')
    S.require(perf_class,'Installed editor performance settings class required')
    perf = U.get_default_object(perf_class)
    throttle = perf.get_editor_property('bThrottleCPUWhenNotForeground')
    names = ['r.GPUCsvStatsEnabled','r.ScreenPercentage','r.VSyncEditor','t.MaxFPS']
    cvars = {name:U.SystemLibrary.get_console_variable_string_value(name) for name in names}
    S.require(all(value!='' for value in cvars.values()), 'Known reversible native CVars required')
    S.require(U.SystemLibrary.get_console_variable_int_value('foliage.ForceLOD')==-1, 'Automatic LOD required')
    before = O.observe(U,N)
    F.world_file(out/'world-before.json.gz',before)
    r.update(result='RUNNING', scope='D3D11 SM5 monoscopic editor; excludes play, physics, stereo and native90 acceptance',
        original_camera=camera_row(original), original_game_view=bool(level.editor_get_game_view()),
        original_throttle=throttle,original_cvars=cvars,path_target_cm=TARGET,path_axis=AXIS,
        samples=[],events=[],screenshots=[],requested_screenshot_dimensions=[2038,788],
        warmup_seconds=4, static_sample_seconds=6, no_scene_or_asset_mutations=True)
    component = U.find_object(None,r['candidate']['component'])
    original_visible = bool(component.get_editor_property('visible'))
    S.require(original_visible and not component.get_editor_property('hidden_in_game') and
        not component.get_editor_property('cast_hidden_shadow'),'Visible trial without hidden shadows required')
    if mode=='START_COST':
        r.update(no_scene_or_asset_mutations=False,temporary_visibility_only=True,
            cost_scope='Only corrected64-tree HISM visibility; 3 visible/hidden pairs at80m. No isolated per-tree or scaling claim.')
    state = dict(active=True,handle=None,started=time.perf_counter(),stage=-1,csv=False,task=None,
        next_shot=4.0, distance=30.0, out=out, receipt=r)
    setattr(U,KEY,state)

    def command(text):
        U.SystemLibrary.execute_console_command(world,text)
        r['events'].append(dict(command=text,seconds=time.perf_counter()-state['started'],
            engine_frame=U.SystemLibrary.get_frame_count()))

    def finish(error=None):
        if not state['active']:
            return
        state['active']=False
        if state['handle'] is not None:
            U.unregister_slate_post_tick_callback(state['handle'])
        failures=[]
        try:
            if state['csv']:
                command('CsvProfile STOP')
                state['csv']=False
        except Exception as exc:
            failures.append(str(exc))
        for name,value in cvars.items():
            try:
                command(name+' '+value)
                S.require(U.SystemLibrary.get_console_variable_string_value(name)==value,'CVar restoration: '+name)
            except Exception as exc:
                failures.append(str(exc))
        try:
            if mode=='START_COST':
                component.set_visibility(original_visible,False)
                S.require(component.get_editor_property('visible')==original_visible,'Trial visibility restored')
            perf.set_editor_property('bThrottleCPUWhenNotForeground',throttle)
            editor.set_level_viewport_camera_info(*original)
            level.editor_set_game_view(r['original_game_view'])
            r['restored_camera']=camera_row(editor.get_level_viewport_camera_info())
            N.C.equal(r['restored_camera'],r['original_camera'],'Camera restored')
            S.require(level.editor_get_game_view()==r['original_game_view'] and
                perf.get_editor_property('bThrottleCPUWhenNotForeground')==throttle,'Editor settings restored')
            after=O.observe(U,N)
            S.compare_world(after,before,N.C)
            F.world_file(out/'world-after.json.gz',after)
            r['dirty_after']=O.dirty_package_names(U)
            S.require(set(r['dirty_after'])==set(original_dirty),'Diagnostic changed dirty-package scope')
        except Exception as exc:
            failures.append(str(exc))
        r.update(result='DIAGNOSTIC_PASS' if not error and not failures else 'FAIL',
            error=error,restore_errors=failures,elapsed_seconds=time.perf_counter()-state['started'])
        if mode=='START_MOTION' and not error:
            images=sorted(out.glob('native-*.png'))
            r['native_capture_files']=[str(x) for x in images]
            if len(images)<20:
                r.update(result='FAIL',error='Incomplete host-native moving screenshot sequence')
        F.write(out/'result.json',r)

    state['finish']=finish
    try:
        perf.set_editor_property('bThrottleCPUWhenNotForeground',False)
        level.editor_set_game_view(True)
        # Fix the editor percentage explicitly; original0 chooses editor policy.
        for name,value in {'r.GPUCsvStatsEnabled':'1','r.ScreenPercentage':'100','r.VSyncEditor':'0','t.MaxFPS':'0'}.items():
            command(name+' '+value)
            S.require(U.SystemLibrary.get_console_variable_string_value(name)==value,'CVar readback: '+name)

        def tick(delta_seconds):
            # FinishLoadingBeforeScreenshot can pump Slate recursively before
            # returning the task. Never advance the camera inside that call.
            if state.get('in_tick'):
                return
            state['in_tick']=True
            try:
                now=time.perf_counter()-state['started']
                if now>75:
                    finish('75-second diagnostic watchdog')
                    return
                if mode in ['START_PROFILE','START_COST']:
                    stage=int(now//10)
                    if stage>=(6 if mode=='START_COST' else 3):
                        finish()
                        return
                    distance=80. if mode=='START_COST' else [30.,80.,180.][stage]
                    local=now-stage*10
                    if stage!=state['stage']:
                        if state['csv']:
                            command('CsvProfile STOP')
                            state['csv']=False
                        state['stage']=stage
                        if mode=='START_COST':
                            visible=stage%2==0
                            component.set_visibility(visible,False)
                            S.require(component.get_editor_property('visible')==visible,'Native trial visibility readback')
                            r['events'].append(dict(stage=stage,trial_visible=visible,instances=component.get_instance_count(),
                                seconds=now,engine_frame=U.SystemLibrary.get_frame_count()))
                        command('CsvProfile STARTFILE='+run_id+'-'+str(stage)+'.csv')
                    if local>=4 and not state['csv']:
                        command('CsvProfile START')
                        state['csv']=True
                else:
                    # Native MCP CaptureViewport is driven serially by the host.
                    # Unlike AutomationLibrary it does not compile screenshot
                    # comparison shaders. The camera advances between calls.
                    if now>=36:
                        finish()
                        return
                    distance=30+150*min(1,max(0,(now-4)/28))
                pose=camera(distance)
                editor.set_level_viewport_camera_info(*pose)
                level.editor_invalidate_viewports()
                actual=camera_row(editor.get_level_viewport_camera_info())
                N.C.equal(actual,camera_row(pose),'Camera write/read')
                r['samples'].append(dict(seconds=now,delta_seconds=delta_seconds,
                    engine_frame=U.SystemLibrary.get_frame_count(),distance_m=distance,camera=actual))
            except Exception:
                finish(traceback.format_exc())
            finally:
                state['in_tick']=False

        state['handle']=U.register_slate_post_tick_callback(tick)
        F.write(out/'result.json',r)
    except Exception:
        finish(traceback.format_exc())
        raise
    return json.dumps(dict(result=r['result'],pid=os.getpid(),receipt=str(out/'result.json')))


def main(mode, run_id):
    S.require(mode in ['INSPECT','START_PROFILE','START_MOTION','START_COST','STATUS','RESTORE'],'Fixed mode required')
    if mode in ['STATUS','RESTORE']:
        state=getattr(U,KEY,{})
        S.require(state and state['out'].name==run_id,'Exact active/finished native task ID required')
        if mode=='RESTORE' and state['active']:
            state['finish']('Explicit cancellation')
        return json.dumps(dict(active=state['active'],result=state['receipt']['result'],receipt=str(state['out']/'result.json')))
    S.require(re.fullmatch(r'[a-z0-9-]{1,70}', run_id), 'Safe ID required')
    out = ROOT/'gates/mcp'/run_id
    S.require(not out.exists(), 'Fresh evidence required')
    out.mkdir(parents=True)
    r = dict(mode=mode, pid=os.getpid(), result='FAIL', acceptance_eligible=False)
    try:
        world = N.world(U)
        S.require(world.get_outermost().get_path_name() == S.MAP, 'Production map required')
        level = U.get_editor_subsystem(U.LevelEditorSubsystem)
        S.require(not level.is_in_play_in_editor() and not O.dirty_package_names(U), 'Clean stopped editor required')
        actor = next(a for a in N.actors(U)[0].values() if a.get_actor_label() == 'Corrected_Pine_Forest_Trial_01')
        components = actor.get_components_by_class(U.HierarchicalInstancedStaticMeshComponent)
        S.require(len(components) == 1 and components[0].get_instance_count() == 64, 'Saved64-tree trial required')
        r['candidate'] = dict(actor=actor.get_path_name(), component=components[0].get_path_name(),
            mesh=components[0].static_mesh.get_path_name(), instances=components[0].get_instance_count())
        profile=S.read(ROOT/'scripts/game/pine_forest_trial.json')
        map_file=ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'
        S.require(S.sha(map_file)==profile['saved_map_sha256'],'Saved trial map required')
        if mode.startswith('START_'):
            return start(mode,run_id,out,r,world,level)
        r['game_view'] = level.editor_get_game_view()
        r['apis'] = {}
        for owner, names in [('AutomationLibrary', ['take_high_res_screenshot', 'get_stat_inc_average']),
                ('UnrealEditorSubsystem', ['get_level_viewport_camera_info', 'set_level_viewport_camera_info']),
                ('LevelEditorSubsystem', ['editor_set_game_view', 'editor_invalidate_viewports']),
                ('SystemLibrary', ['get_frame_count', 'get_game_time_in_seconds'])]:
            cls = getattr(U, owner, None)
            r['apis'][owner] = {name: str(getattr(cls, name).__doc__) if hasattr(cls, name) else None for name in names}
        r['tick_api'] = {name: str(getattr(U,name).__doc__) for name in ['register_slate_post_tick_callback','unregister_slate_post_tick_callback']}
        names = ['r.RHI.Name','r.VSync','r.VSyncEditor','t.MaxFPS','r.ScreenPercentage','r.DynamicRes.OperationMode',
            'foliage.ForceLOD','foliage.LODDistanceScale','r.GPUCsvStatsEnabled','r.GPUStatsEnabled','r.EyeAdaptationQuality']
        r['cvars'] = {name:U.SystemLibrary.get_console_variable_string_value(name) for name in names}
        F.world_file(out/'world-before.json.gz', O.observe(U,N))
        r['result'] = 'INSPECT_PASS'
    except Exception as error:
        r.update(error=str(error), traceback=traceback.format_exc())
    F.write(out/'result.json',r)
    S.require(r['result']!='FAIL',r.get('error','Failed'))
    return json.dumps(r)
