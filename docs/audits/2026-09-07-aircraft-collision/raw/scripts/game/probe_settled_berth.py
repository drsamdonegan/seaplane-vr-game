"""Bounded, unpowered SIE berth observation; release only the transient rigid fixture.

No saved asset changes, player input, compliant-joint activation or flight acceptance.
Run through Unreal MCP, then StopPIE to discard the diagnostic scene mutation.
"""
from pathlib import Path
import hashlib
import importlib.util
import json
import math
import os
import re
import time
import traceback
import unreal as U

ROOT = Path(__file__).absolute().parents[2]
STATE = {}


def xyz(v):
    return [float(v.x), float(v.y), float(v.z)]


def pose(t):
    return dict(position_cm=xyz(t.translation), rotation_xyzw=[float(t.rotation.x), float(t.rotation.y), float(t.rotation.z), float(t.rotation.w)], scale=xyz(t.scale3d))


def module(name, relative):
    spec = importlib.util.spec_from_file_location(name, ROOT / relative)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def sample(actor):
    body = actor.get_editor_property('physics_body')
    telemetry = actor.get_editor_property('flight_model').get_telemetry()
    router = actor.get_editor_property('input_router')
    assert telemetry.get_editor_property('completed_physics_valid') and body.is_simulating_physics()
    assert not router.is_engine_running() and router.get_throttle() == 0
    assert all(getattr(router, 'get_' + n)() == 0 for n in ('pitch', 'roll', 'yaw', 'pitch_trim_rate'))
    assert telemetry.get_editor_property('engine_rpm') < 5 and telemetry.get_editor_property('engine_torque_nm') == 0
    assert telemetry.get_editor_property('clamped_water_panels') == 0
    native = body.get_native_mass_properties()
    assert native.get_editor_property('valid') and not native.get_editor_property('inertia_conditioning_enabled')
    source = actor.resolve_mooring_socket_source()
    assert source
    row = dict(simulation_s=float(telemetry.get_editor_property('completed_simulation_time_seconds')),
               body=pose(body.get_world_transform()), velocity_cm_s=xyz(body.get_physics_linear_velocity()),
               angular_velocity_deg_s=xyz(body.get_physics_angular_velocity_in_degrees()),
               bow=pose(source.get_socket_transform(actor.get_editor_property('mooring_socket_name'))),
               mass_kg=float(native.get_editor_property('mass_kg')),
               inertia_conditioning_enabled=False,
               fixture_broken=bool(actor.get_editor_property('dock_fixture').is_broken()))
    for name in ('buoyancy_n', 'displaced_volume_m3', 'pitch_deg', 'roll_deg', 'heading_deg', 'thrust_n', 'engine_rpm', 'engine_torque_nm', 'wet_probes'):
        row[name] = float(telemetry.get_editor_property(name))
    assert all(math.isfinite(v) for key, v in row.items() if isinstance(v, (int, float)))
    assert all(math.isfinite(v) for key in ('velocity_cm_s', 'angular_velocity_deg_s') for v in row[key])
    return row


def write():
    (STATE['run'] / 'result.json').write_text(json.dumps(STATE['report'], indent=2) + '\n', encoding='utf-8')


def finish(error=None):
    handle = STATE.pop('handle', None)
    if handle is not None:
        U.unregister_slate_post_tick_callback(handle)
    report = STATE['report']
    report['wall_seconds'] = time.monotonic() - STATE['started']
    report['result'] = 'FAIL' if error else 'OBSERVED'
    if error:
        report['error'] = str(error)
        report['traceback'] = traceback.format_exc()
    rows = report['samples']
    if rows:
        report['observed_simulation_seconds'] = rows[-1]['simulation_s'] - report['initial']['simulation_s']
        tail = [r for r in rows if rows[-1]['simulation_s'] - r['simulation_s'] <= 5]
        span = tail[-1]['simulation_s'] - tail[0]['simulation_s']
        travel = [max(r['body']['position_cm'][i] for r in tail) - min(r['body']['position_cm'][i] for r in tail) for i in range(3)]
        speed = max(math.sqrt(sum(v*v for v in r['velocity_cm_s'])) for r in tail)
        angular = max(math.sqrt(sum(v*v for v in r['angular_velocity_deg_s'])) for r in tail)
        report['tail_observation'] = dict(span_seconds=span, position_range_cm=travel, max_speed_cm_s=speed, max_angular_speed_deg_s=angular,
            settled_candidate=span >= 4.5 and max(travel) < 2 and speed < 1 and angular < .1,
            note='Observation thresholds only; no compliant berth, gangway clearance, boarding or soak acceptance.')
        report['final'] = rows[-1]
    report['saved_content_unchanged'] = STATE['baseline'].files() == STATE['saved']
    if not report['saved_content_unchanged']:
        report['result'] = 'FAIL'
        report['error'] = 'Saved Content changed during transient observation'
    write()


def tick(_delta):
    try:
        assert time.monotonic() - STATE['started'] < 90, 'Observation exceeded 90 wall seconds'
        world = U.get_editor_subsystem(U.UnrealEditorSubsystem).get_game_world()
        assert world and world.get_path_name() == STATE['world'], 'SIE world changed during observation'
        row = sample(STATE['actor'])
        assert row['fixture_broken'], 'Diagnostic rigid fixture became active again'
        report = STATE['report']
        elapsed = row['simulation_s'] - report['initial']['simulation_s']
        assert elapsed >= 0, 'Completed solver clock regressed'
        if row['simulation_s'] - STATE['last_sample'] >= .1 or elapsed >= 20:
            report['samples'].append(row)
            STATE['last_sample'] = row['simulation_s']
        if elapsed >= 20:
            finish()
    except Exception as error:
        finish(error)


def start(run_id):
    assert not STATE, 'One probe per loaded module'
    assert re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,69}', run_id or '')
    run = ROOT / 'gates/mcp' / run_id
    run.mkdir(parents=True, exist_ok=False)
    C = module('_settled_berth_baseline', 'scripts/game/audit_gangway_pose_fixture.py')
    saved = C.files()
    assert saved == C.read(ROOT / C.BASELINE)['content_after'], 'Saved baseline changed'
    assert not U.EditorLoadingAndSavingUtils.get_dirty_content_packages() and not U.EditorLoadingAndSavingUtils.get_dirty_map_packages()
    world = U.get_editor_subsystem(U.UnrealEditorSubsystem).get_game_world()
    assert world and 'UEDPIE_' in world.get_path_name() and 'L_IslandJourney_V1' in world.get_path_name()
    actors = [a for a in U.GameplayStatics.get_all_actors_of_class(world, U.SeaplaneJourneyAircraft)
              if 'navruntime:aircraft' in [str(t) for t in a.get_editor_property('tags')]]
    assert len(actors) == 1
    actor = actors[0]
    initial = sample(actor)
    assert not initial['fixture_broken'] and math.sqrt(sum(v*v for v in initial['velocity_cm_s'])) < 1
    gangway = actor.get_editor_property('gangway')
    assert gangway and gangway.get_gangway_state() == U.SeaplaneGangwayState.BOARD
    parts = {name: pose(gangway.get_editor_property(name).get_world_transform()) for name in
             ('crossarm_render', 'crossarm_query', 'crossarm_vehicle', 'boarding_step_render', 'boarding_step_query', 'boarding_step_vehicle')}
    bound = ['scripts/game/probe_settled_berth.py', 'unreal/SeaplaneVR/Content/Python/seaplane_toolset/builders.py',
             'gates/test_build_provenance.json', 'unreal/SeaplaneVR/Binaries/Win64/UnrealEditor-SeaplaneVR.dll']
    report = dict(schema='stationary-berth-observation-v1', run_id=run_id, pid=os.getpid(), result='RUNNING',
                  world=world.get_path_name(), initial=initial, gangway_state=str(gangway.get_gangway_state()), gangway_parts=parts,
                  samples=[], saved_content_packages=len(saved), saved_mutation=False, transient_fixture_release=False,
                  input_sha256={p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in bound},
                  whole_game_acceptance=False, contact_note='Existing gangway and dock collision remain active. Do not assume this is an unconstrained hydrostatic equilibrium.')
    STATE.update(run=run, report=report, actor=actor, world=world.get_path_name(), baseline=C, saved=saved,
                 started=time.monotonic(), last_sample=initial['simulation_s'])
    write()
    try:
        actor.get_editor_property('dock_fixture').break_constraint()
        assert actor.get_editor_property('dock_fixture').is_broken()
        report['transient_fixture_release'] = True
        actor.get_editor_property('physics_body').wake_all_rigid_bodies()
        STATE['handle'] = U.register_slate_post_tick_callback(tick)
        write()
    except Exception as error:
        finish(error)
        raise
    return json.dumps(dict(result=report['result'], run_id=run_id, pid=os.getpid(), result_path=str(run / 'result.json'), stop_pie_after_observation=True))
