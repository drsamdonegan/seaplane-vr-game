"""Finite, reversible Unreal MCP shadow contribution diagnostics."""
from pathlib import Path
import gzip
import importlib.util
import json
import os
import re
import time
import traceback
import unreal as U

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('_shore_cost_shared', ROOT/'scripts/game/aircraft_fittings_native.py')
A = importlib.util.module_from_spec(spec)
spec.loader.exec_module(A)
S, N, O, F = A.S, A.N, A.O, A.F
KEY = '_seaplane_shadow_cost_state'
BASE = ROOT/'gates/mcp/shore-continuity-fresh-audit-1'
PROFILE = ROOT/'scripts/game/shadow_attribution.json'


def camera_row(value):
    p, r = value
    return dict(location_cm=[p.x, p.y, p.z], rotation_deg=[r.pitch, r.yaw, r.roll])


def camera(row):
    return U.Vector(*row['location_cm']), U.Rotator(pitch=row['rotation_deg'][0], yaw=row['rotation_deg'][1], roll=row['rotation_deg'][2])


def main(mode, run_id):
    if mode in ['STATUS', 'RESTORE']:
        state = getattr(U, KEY, {})
        S.require(state and state['out'].name == run_id, 'Exact active or finished shadow task required')
        if mode == 'RESTORE' and state['active']:
            state['finish']('Explicit cancellation')
        return json.dumps(dict(active=state['active'], result=state['receipt']['result'], receipt=str(state['out']/'result.json')))
    p = S.read(PROFILE)
    S.require(mode in p['runs'] and run_id == p['runs'][mode]['run_id'], 'One defined bounded shadow run required')
    S.require(not getattr(U, KEY, {}).get('active'), 'Previous shadow diagnostic still active')
    inspection = S.read(ROOT/p['inspection'])
    S.require(inspection['pid'] == os.getpid(), 'Same inspected editor required')
    out = ROOT/'gates/mcp'/run_id
    S.require(not out.exists(), 'Preserve previous diagnostic')
    out.mkdir(parents=True)
    r = dict(result='FAIL', mode=mode, pid=os.getpid(), helper_sha256=S.sha(Path(__file__)), acceptance_eligible=False)
    try:
        world = N.world(U)
        level = U.get_editor_subsystem(U.LevelEditorSubsystem)
        S.require(world.get_outermost().get_path_name() == S.MAP and not level.is_in_play_in_editor() and not O.dirty_package_names(U), 'Clean production editor required')
        before = O.observe(U,N)
        S.compare_world(before, json.loads(gzip.decompress((BASE/'world-after.json.gz').read_bytes())), N.C)
        packages = A.packages()
        S.require(packages == inspection['packages'], 'Current saved package bytes required')
        F.world_file(out/'world-before.json.gz', before)
        group = p['runs'][mode]['group']
        rule = p['runs'][mode]
        if 'cvar' in rule:
            components = []
            S.require(U.SystemLibrary.get_console_variable_string_value(rule['cvar']) == rule['original'], 'Inspected shadow policy baseline required')
            S.require(U.SystemLibrary.get_console_variable_string_value('r.Shadow.LODDistanceFactor') == '1', 'Preserve nearest shadow LOD distance factor')
            r.update(group=group, components=[], cvar_control=rule)
        else:
            components = [U.find_object(None,path) for path in p['groups'][group]]
            S.require(components and all(c and c.get_editor_property('cast_shadow') and c.get_editor_property('visible') and not c.get_editor_property('hidden_in_game') for c in components), 'Inspected visible shadow casters required')
            r.update(group=group, components=p['groups'][group], original_shadow_flags=[bool(c.get_editor_property('cast_shadow')) for c in components])
        return start(mode,run_id,out,r,p,world,level,components,before,packages)
    except Exception:
        r.update(error=traceback.format_exc())
        F.write(out/'result.json',r)
        raise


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
             map_sha256=packages[A.MAPFILE], temporary_shadow_flags_only=not is_cvar, temporary_cvar_control_only=is_cvar)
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
            c.set_cast_shadow(levels[name])
            S.require(c.get_editor_property('cast_shadow') == levels[name], 'Shadow flag readback')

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
        r.update(result='SHADOW_DIAGNOSTIC_PASS' if not error and not failures else 'FAIL', error=error, restore_errors=failures, elapsed_seconds=time.perf_counter()-state['started'])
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
                    row['policy' if is_cvar else 'shadows'] = name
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
