"""Finite, reversible Unreal MCP substrate cost and camera diagnostics."""
from pathlib import Path
import gzip
import importlib.util
import json
import os
import re
import time
import traceback
import unreal as U

ROOT = Path('C:/Users/User/Desktop/seaplane-vr-game')
spec = importlib.util.spec_from_file_location('_shore_cost_shared', ROOT/'scripts/game/aircraft_fittings_native.py')
A = importlib.util.module_from_spec(spec)
spec.loader.exec_module(A)
S, N, O, F = A.S, A.N, A.O, A.F
KEY = '_seaplane_shore_cost_motion'
BASE = ROOT/'gates/mcp/shore-continuity-fresh-audit-1'
INSPECTION = ROOT/'gates/mcp/shore-cost-inspect-1/result.json'
PROFILE = ROOT/'scripts/game/shore_cost_motion.json'


def camera_row(value):
    p, r = value
    return dict(location_cm=[p.x, p.y, p.z], rotation_deg=[r.pitch, r.yaw, r.roll])


def camera(row):
    return U.Vector(*row['location_cm']), U.Rotator(pitch=row['rotation_deg'][0], yaw=row['rotation_deg'][1], roll=row['rotation_deg'][2])


def main(mode, run_id):
    S.require(mode in ['INSPECT', 'START_PIER', 'START_BOARDING', 'START_MOTION', 'STATUS', 'RESTORE'], 'Fixed diagnostic mode required')
    S.require(re.fullmatch('[a-z0-9-]{1,70}', run_id), 'Safe run ID required')
    if mode in ['STATUS', 'RESTORE']:
        state = getattr(U, KEY, {})
        S.require(state and state['out'].name == run_id, 'Exact live or finished task required')
        if mode == 'RESTORE' and state['active']:
            state['finish']('Explicit cancellation')
        return json.dumps(dict(active=state['active'], result=state['receipt']['result'], receipt=str(state['out']/'result.json')))
    S.require(not getattr(U, KEY, {}).get('active'), 'An existing diagnostic is active')
    out = ROOT/'gates/mcp'/run_id
    S.require(not out.exists(), 'Retain earlier evidence')
    out.mkdir(parents=True)
    r = dict(result='FAIL', mode=mode, pid=os.getpid(), helper_sha256=S.sha(Path(__file__)), acceptance_eligible=False)
    try:
        p = S.read(PROFILE)
        world = N.world(U)
        level = U.get_editor_subsystem(U.LevelEditorSubsystem)
        S.require(world.get_outermost().get_path_name() == S.MAP and not level.is_in_play_in_editor() and not O.dirty_package_names(U), 'Clean production editor required')
        before = O.observe(U, N)
        S.compare_world(before, json.loads(gzip.decompress((BASE/'world-after.json.gz').read_bytes())), N.C)
        packages = A.packages()
        S.require(packages == S.read(BASE/'result.json')['packages'], 'Current saved package baseline required')
        F.world_file(out/'world-before.json.gz', before)
        components = []
        r['targets'] = []
        for path in p['components']:
            c = U.find_object(None, path)
            S.require(c and c.get_num_materials() == 1 and c.get_material(0).get_path_name() == p['corrected_material'], 'Current single material binding required')
            components.append(c)
            r['targets'].append(dict(component=path, mesh=c.static_mesh.get_path_name(), material=c.get_material(0).get_path_name(), collision=str(c.get_collision_enabled())))
        if mode == 'INSPECT':
            names = ['r.RHI.Name', 'r.VSync', 'r.VSyncEditor', 't.MaxFPS', 'r.ScreenPercentage', 'r.DynamicRes.OperationMode', 'foliage.ForceLOD', 'r.GPUCsvStatsEnabled', 'r.EyeAdaptationQuality']
            r.update(result='SHORE_COST_INSPECTED', actors=len(before['actors']), packages=packages, cvars={name: U.SystemLibrary.get_console_variable_string_value(name) for name in names})
            F.write(out/'result.json', r)
            return json.dumps(dict(result=r['result'], receipt=str(out/'result.json'), pid=os.getpid()))
        S.require(S.read(INSPECTION)['pid'] == os.getpid(), 'Same inspected editor required')
        S.require(run_id == p['run_ids'][mode], 'One bounded run per defined diagnostic; no silent repeats')
        return start(mode, run_id, out, r, p, world, level, components, before, packages)
    except Exception:
        r.update(error=traceback.format_exc())
        F.write(out/'result.json', r)
        raise


def start(mode, run_id, out, r, p, world, level, components, before, packages):
    editor = U.get_editor_subsystem(U.UnrealEditorSubsystem)
    original = editor.get_level_viewport_camera_info()
    S.require(original, 'Editor viewport required')
    perf = U.get_default_object(U.load_class(None, '/Script/UnrealEd.EditorPerformanceSettings'))
    throttle = perf.get_editor_property('bThrottleCPUWhenNotForeground')
    names = ['r.GPUCsvStatsEnabled', 'r.ScreenPercentage', 'r.VSyncEditor', 't.MaxFPS']
    cvars = {name: U.SystemLibrary.get_console_variable_string_value(name) for name in names}
    S.require(all(v != '' for v in cvars.values()), 'Known reversible CVars required')
    S.require(U.SystemLibrary.get_console_variable_int_value('foliage.ForceLOD') == -1, 'Automatic foliage LOD required')
    materials = {path: U.load_asset(path) for row in p['bindings'] for path in (row['old'],row['new'])}
    S.require(all(materials.values()), 'All existing material assets required')
    original_dirty = O.dirty_package_names(U)
    S.require(set(original_dirty) <= {S.MAP}, 'Only owned map preview may be dirty')
    motion = mode == 'START_MOTION'
    order = p['orders'].get(mode, [])
    r.update(result='RUNNING', scope='Monoscopic D3D11 SM5 editor; no play, physics, stereo or native90 acceptance',
             original_camera=camera_row(original), original_game_view=bool(level.editor_get_game_view()),
             original_throttle=throttle, original_cvars=cvars, samples=[], events=[], stages=[],
             warmup_seconds=4, sample_seconds=6, material_order=order, package_count=len(packages),
             map_sha256=packages[A.MAPFILE], temporary_material_assignments_only=not motion)
    state = dict(active=True, handle=None, started=time.perf_counter(), stage=-1, stage_started=0., csv=False, in_tick=False, out=out, receipt=r)
    setattr(U, KEY, state)

    def command(value):
        U.SystemLibrary.execute_console_command(world, value)
        r['events'].append(dict(command=value, seconds=time.perf_counter()-state['started'], engine_frame=U.SystemLibrary.get_frame_count()))

    def binding(name):
        for row in p['bindings']:
            c=U.load_object(None,row['component']);path=row['old' if name=='corrected' else 'new']
            c.set_material(row['slot'],materials[path])
            S.require(c.get_material(row['slot']).get_path_name()==path,'Exact per-slot material readback')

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
            binding('corrected')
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
            N.C.equal(r['dirty_after'],original_dirty,'Exact owned preview dirty state restored')
            S.require(A.packages() == packages, 'Preserve every saved native package byte')
        except Exception as exc:
            failures.append(str(exc))
        r.update(result='SHORE_DIAGNOSTIC_PASS' if not error and not failures else 'FAIL', error=error, restore_errors=failures, elapsed_seconds=time.perf_counter()-state['started'])
        F.write(out/'result.json', r)

    state['finish'] = finish
    try:
        perf.set_editor_property('bThrottleCPUWhenNotForeground', False)
        level.editor_set_game_view(True)
        for name, value in {'r.GPUCsvStatsEnabled': '1', 'r.ScreenPercentage': '100', 'r.VSyncEditor': '0', 't.MaxFPS': '0'}.items():
            command(name+' '+value)
            S.require(U.SystemLibrary.get_console_variable_string_value(name) == value, 'CVar readback '+name)
        if motion and p.get('motion_material'):binding(p['motion_material'])

        def tick(delta_seconds):
            if state['in_tick']:
                return
            state['in_tick'] = True
            try:
                now = time.perf_counter()-state['started']
                if now > 75:
                    finish('75-second diagnostic watchdog')
                    return
                if motion:
                    if now >= 36:
                        finish()
                        return
                    fraction = min(1., max(0., (now-4)/28))
                    first, last = p['views']['pier'], p['views']['boarding']
                    pose_row = {k: [a+(b-a)*fraction for a,b in zip(first[k],last[k])] for k in first}
                else:
                    if state['stage'] < 0 or now-state['stage_started'] >= 10:
                        if state['csv']:
                            command('CsvProfile STOP')
                            state['csv'] = False
                        state['stage'] += 1
                        if state['stage'] == len(order):
                            finish()
                            return
                        state['stage_started'] = now
                        name = order[state['stage']]
                        binding(name)
                        filename = run_id+'-'+str(state['stage'])+'.csv'
                        command('CsvProfile STARTFILE='+filename)
                        r['stages'].append(dict(stage=state['stage'], material=name, file=filename, seconds=now, engine_frame=U.SystemLibrary.get_frame_count()))
                    if now-state['stage_started'] >= 4 and not state['csv']:
                        command('CsvProfile START')
                        state['csv'] = True
                    pose_row = p['views']['pier' if mode == 'START_PIER' else 'boarding']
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
