"""Finite native visibility cost review; adapted from completed CSV-footer runner."""
from pathlib import Path
import gzip,importlib.util,json,os,re,time,traceback
import unreal as U
ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('_crown_cost_native',ROOT/'scripts/game/broadleaf_trial.py');B=importlib.util.module_from_spec(spec);spec.loader.exec_module(B)
S,N,O,F,A=B.S,B.N,B.O,B.F,B.A
KEY='_seaplane_broadleaf_cost_state'
def camera_row(value):
    p,r=value
    return dict(location_cm=[p.x,p.y,p.z],rotation_deg=[r.pitch,r.yaw,r.roll])
def camera(row):return U.Vector(*row['location_cm']),U.Rotator(pitch=row['rotation_deg'][0],yaw=row['rotation_deg'][1],roll=row['rotation_deg'][2])
def main(mode,run_id):
    if mode in ['STATUS','RESTORE']:
        state=getattr(U,KEY,{})
        S.require(state and state['out'].name==run_id,'Exact cost task required')
        if mode=='RESTORE' and state['active']:state['finish']('Explicit cancellation')
        return json.dumps(dict(active=state['active'],result=state['receipt']['result'],receipt=str(state['out']/'result.json')))
    S.require(mode=='START' and re.fullmatch('[a-z0-9-]{1,70}',run_id),'Fixed cost operation required')
    S.require(not getattr(U,KEY,{}).get('active'),'Previous cost active')
    out=ROOT/'gates/mcp'/run_id;S.require(not out.exists(),'Fresh cost receipt required');out.mkdir(parents=True)
    r=dict(result='FAIL',mode=mode,pid=os.getpid(),helper_sha256=S.sha(Path(__file__)),acceptance_eligible=False)
    try:
        p=S.read(B.PROFILE);prior=S.read(ROOT/p['trial_saved_receipt']);fresh=S.read(ROOT/'gates/mcp/broadleaf-forest-fresh-1/result.json')
        S.require(fresh['pid']==os.getpid() and fresh['result']=='BROADLEAF_FOREST_AUDIT_PASS','Fresh native inspection required')
        world=N.world(U);level=U.get_editor_subsystem(U.LevelEditorSubsystem)
        S.require(world.get_outermost().get_path_name()==S.MAP and not level.is_in_play_in_editor() and not O.dirty_package_names(U),'Clean NoPIE editor required')
        before=O.observe(U,N);S.compare_world(before,json.loads(gzip.decompress((ROOT/p['trial_saved_receipt']).with_name('world-after.json.gz').read_bytes())),N.C)
        packages=A.packages();S.require(packages==prior['packages'],'Saved native bytes required');F.world_file(out/'world-before.json.gz',before)
        actors=[a for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors() if a.get_actor_label()==p['scene_label']];S.require(len(actors)==1,'Exact64-crown group required')
        plan=S.read(ROOT/p['trial_plan']);r['candidate']=B.candidate(p,plan,actors[0]);c=B.H.live_hism(actors[0]);S.require(not c.get_editor_property('cast_hidden_shadow'),'Hidden control must not cast shadow')
        views=S.read(ROOT/'gates/forest-native/views.json')['views'];v=next(x for x in views if x['name']=='crown-distance')['arguments']['captureTransform'];loc=v['location'];rot=v['rotation']
        setup=dict(runs={'START':dict(group='coastal_crowns')},orders={'START':['enabled','disabled','disabled','enabled','enabled','disabled']},camera=dict(location_cm=[loc[k] for k in ['x','y','z']],rotation_deg=[rot[k] for k in ['pitch','yaw','roll']]),capture_frames=240,watchdog_seconds=120)
        r['cost_scope']='64 coastal crown HISM visible minus hidden at the held80m camera. Includes shadow contribution. Does not compare removed original64 trees, predict18367-tree rollout, or establish stereo budget.'
        return start(mode,run_id,out,r,setup,world,level,[c],before,packages)
    except Exception:
        r.update(error=traceback.format_exc());F.write(out/'result.json',r);raise

def start(mode, run_id, out, r, p, world, level, components, before, packages):
    editor = U.get_editor_subsystem(U.UnrealEditorSubsystem)
    original = editor.get_level_viewport_camera_info()
    S.require(original, 'Editor viewport required')
    perf = U.get_default_object(U.load_class(None, '/Script/UnrealEd.EditorPerformanceSettings'))
    throttle = perf.get_editor_property('bThrottleCPUWhenNotForeground')
    names = ['r.GPUCsvStatsEnabled', 'r.ScreenPercentage', 'r.VSyncEditor', 't.MaxFPS']
    rule = p['runs'][mode]
    is_cvar = 'cvar' in rule
    if is_cvar:
        names.append(rule['cvar'])
    cvars = {name: U.SystemLibrary.get_console_variable_string_value(name) for name in names}
    S.require(all(v != '' for v in cvars.values()), 'Known reversible CVars required')
    S.require(U.SystemLibrary.get_console_variable_int_value('foliage.ForceLOD') == -1, 'Automatic foliage LOD required')
    levels = {'baseline':rule['original'], 'candidate':rule['candidate']} if is_cvar else {'enabled': True, 'disabled': False}
    order = p['orders'].get(mode, [])
    r.update(result='RUNNING', scope='Monoscopic D3D11 SM5 editor; no play, physics, stereo or native90 acceptance',
             original_camera=camera_row(original), original_game_view=bool(level.editor_get_game_view()),
             original_throttle=throttle, original_cvars=cvars, samples=[], events=[], stages=[],
             warmup_seconds=4, capture_frames=p['capture_frames'], control_order=order, package_count=len(packages),
             map_sha256=packages[A.MAPFILE], temporary_visibility_only=not is_cvar, temporary_cvar_control_only=is_cvar)
    state = dict(active=True, handle=None, started=time.perf_counter(), stage=-1, stage_started=0., csv=False, in_tick=False, out=out, receipt=r, last_tick=0., filename=None)
    setattr(U, KEY, state)

    def command(value):
        U.SystemLibrary.execute_console_command(world, value)
        r['events'].append(dict(command=value, seconds=time.perf_counter()-state['started'], engine_frame=U.SystemLibrary.get_frame_count()))

    def binding(name):
        if is_cvar:
            command(rule['cvar']+' '+levels[name])
            S.require(U.SystemLibrary.get_console_variable_string_value(rule['cvar']) == levels[name], 'Shadow policy readback')
            return
        for c in components:
            c.set_visibility(levels[name],False)
            S.require(c.get_editor_property('visible') == levels[name], 'Visibility readback')

    def finish(error=None):
        if not state['active']:
            return
        state['active'] = False
        if state['handle'] is not None:
            U.unregister_slate_post_tick_callback(state['handle'])
        failures = []
        try:
            if state['csv']:
                command('CsvProfile STOP')
                state['csv'] = False
        except Exception as exc:
            failures.append(str(exc))
        try:
            binding('baseline' if is_cvar else 'enabled')
        except Exception as exc:
            failures.append(str(exc))
        for name, value in cvars.items():
            try:
                command(name+' '+value)
                S.require(U.SystemLibrary.get_console_variable_string_value(name) == value, 'Restore '+name)
            except Exception as exc:
                failures.append(str(exc))
        try:
            perf.set_editor_property('bThrottleCPUWhenNotForeground', throttle)
            editor.set_level_viewport_camera_info(*original)
            level.editor_set_game_view(r['original_game_view'])
            r['restored_camera'] = camera_row(editor.get_level_viewport_camera_info())
            N.C.equal(r['restored_camera'], r['original_camera'], 'Camera restoration')
            S.require(level.editor_get_game_view() == r['original_game_view'] and perf.get_editor_property('bThrottleCPUWhenNotForeground') == throttle, 'Editor settings restoration')
            after = O.observe(U, N)
            S.compare_world(after, before, N.C)
            F.world_file(out/'world-after.json.gz', after)
            r['dirty_after'] = O.dirty_package_names(U)
            S.require(not r['dirty_after'] and A.packages() == packages, 'Preserve all native package bytes and clean state')
        except Exception as exc:
            failures.append(str(exc))
        r.update(result='BROADLEAF_COST_PASS' if not error and not failures else 'FAIL', error=error, restore_errors=failures, elapsed_seconds=time.perf_counter()-state['started'])
        F.write(out/'result.json', r)

    state['finish'] = finish
    try:
        perf.set_editor_property('bThrottleCPUWhenNotForeground', False)
        level.editor_set_game_view(True)
        for name, value in {'r.GPUCsvStatsEnabled': '1', 'r.ScreenPercentage': '100', 'r.VSyncEditor': '0', 't.MaxFPS': '0'}.items():
            command(name+' '+value)
            S.require(U.SystemLibrary.get_console_variable_string_value(name) == value, 'CVar readback '+name)

        def tick(delta_seconds):
            if state['in_tick']:
                return
            state['in_tick'] = True
            try:
                now = time.perf_counter()-state['started']
                if now > p['watchdog_seconds']:
                    finish('120-second diagnostic watchdog')
                    return
                complete = False
                if state['csv']:
                    file = ROOT/'unreal/SeaplaneVR/Saved/Profiling/CSV'/state['filename']
                    if file.exists() and file.stat().st_size:
                        try:
                            with file.open('rb') as stream:
                                stream.seek(max(0,file.stat().st_size-65536))
                                lines = stream.read().splitlines()
                            complete = bool(lines and lines[-1].startswith(b'[HasHeaderRowAtEnd],1,'))
                        except PermissionError:
                            # The native writer holds this lock while capturing.
                            # Keep the same capture alive and re-poll its footer.
                            r['csv_writer_lock_observations'] = r.get('csv_writer_lock_observations',0)+1
                if state['stage'] < 0 or complete:
                    if state['csv']:
                        state['csv'] = False
                    state['stage'] += 1
                    if state['stage'] == len(order):
                        finish()
                        return
                    state['stage_started'] = now
                    name = order[state['stage']]
                    binding(name)
                    filename = run_id+'-'+str(state['stage'])+'.csv'
                    state['filename'] = filename
                    S.require(not (ROOT/'unreal/SeaplaneVR/Saved/Profiling/CSV'/filename).exists(), 'Fresh CSV filename required')
                    command('CsvProfile STARTFILE='+filename)
                    row = dict(stage=state['stage'], file=filename, seconds=now, engine_frame=U.SystemLibrary.get_frame_count())
                    row['policy' if is_cvar else 'visibility'] = name
                    r['stages'].append(row)
                if not state['csv'] and now-state['last_tick'] > .5:
                    state['stage_started'] = now
                    r['events'].append(dict(warmup_restarted_after_gap=True, seconds=now, stage=state['stage']))
                state['last_tick'] = now
                if now-state['stage_started'] >= 4 and not state['csv']:
                    command('CsvProfile FRAMES='+str(p['capture_frames']))
                    state['csv'] = True
                pose_row = p['camera']
                pose = camera(pose_row)
                editor.set_level_viewport_camera_info(*pose)
                level.editor_invalidate_viewports()
                actual = camera_row(editor.get_level_viewport_camera_info())
                N.C.equal(actual, camera_row(pose), 'Camera readback')
                r['samples'].append(dict(seconds=now, delta_seconds=delta_seconds, engine_frame=U.SystemLibrary.get_frame_count(), stage=state['stage'], camera=actual, requested_camera=pose_row))
            except Exception:
                finish(traceback.format_exc())
            finally:
                state['in_tick'] = False

        state['handle'] = U.register_slate_post_tick_callback(tick)
        F.write(out/'result.json', r)
    except Exception:
        finish(traceback.format_exc())
        raise
    return json.dumps(dict(result=r['result'], pid=os.getpid(), receipt=str(out/'result.json')))
