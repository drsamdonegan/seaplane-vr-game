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
KEY = '_seaplane_cliff_relief14_cost_motion'
BASE = ROOT/'gates/mcp/shore-continuity-fresh-audit-1'
INSPECTION = ROOT/'gates/mcp/shore-cost-inspect-1/result.json'
PROFILE = ROOT/'scripts/game/shore_cost_motion.json'


def camera_row(value):
    p, r = value
    return dict(location_cm=[p.x, p.y, p.z], rotation_deg=[r.pitch, r.yaw, r.roll])


def camera(row):
    return U.Vector(*row['location_cm']), U.Rotator(pitch=row['rotation_deg'][0], yaw=row['rotation_deg'][1], roll=row['rotation_deg'][2])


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
    meshes = {path: U.load_asset(path) for row in p['bindings'] for path in (row['old'],row['new'])}
    S.require(all(meshes.values()), 'All existing mesh assets required')
    original_dirty = O.dirty_package_names(U)
    S.require(set(original_dirty) <= {S.MAP}, 'Only owned map preview may be dirty')
    motion = mode == 'START_MOTION'
    order = p['orders'].get(mode, [])
    r.update(result='RUNNING', scope='Monoscopic D3D11 SM5 editor; no play, physics, stereo or native90 acceptance',
             original_camera=camera_row(original), original_game_view=bool(level.editor_get_game_view()),
             original_throttle=throttle, original_cvars=cvars, samples=[], events=[], stages=[],
             warmup_seconds=4, sample_seconds=6, geometry_order=order, package_count=len(packages),
             map_sha256=packages[A.MAPFILE], temporary_mesh_assignments_only=not motion)
    state = dict(active=True, handle=None, started=time.perf_counter(), stage=-1, stage_started=0., csv=False, in_tick=False, out=out, receipt=r)
    setattr(U, KEY, state)

    def command(value):
        U.SystemLibrary.execute_console_command(world, value)
        r['events'].append(dict(command=value, seconds=time.perf_counter()-state['started'], engine_frame=U.SystemLibrary.get_frame_count()))

    def binding(name):
        for row in p['bindings']:
            c=U.load_object(None,row['component']);path=row['old' if name=='candidate' else 'new']
            overrides=list(c.get_editor_property('override_materials'))
            if c.static_mesh.get_path_name()!=path:S.require(c.set_static_mesh(meshes[path]),'Assign owned diagnostic mesh')
            c.set_editor_property('override_materials',overrides)
            S.require(c.static_mesh.get_path_name()==path,'Exact diagnostic mesh readback')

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
            binding('candidate')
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
        r.update(result='CLIFF_DIAGNOSTIC_PASS' if not error and not failures else 'FAIL', error=error, restore_errors=failures, elapsed_seconds=time.perf_counter()-state['started'])
        F.write(out/'result.json', r)

    state['finish'] = finish
    try:
        perf.set_editor_property('bThrottleCPUWhenNotForeground', False)
        level.editor_set_game_view(True)
        for name, value in {'r.GPUCsvStatsEnabled': '1', 'r.ScreenPercentage': '100', 'r.VSyncEditor': '0', 't.MaxFPS': '0'}.items():
            command(name+' '+value)
            S.require(U.SystemLibrary.get_console_variable_string_value(name) == value, 'CVar readback '+name)
        if motion and p.get('motion_geometry'):binding(p['motion_geometry'])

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
                        r['stages'].append(dict(stage=state['stage'], geometry=name, file=filename, seconds=now, engine_frame=U.SystemLibrary.get_frame_count()))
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
