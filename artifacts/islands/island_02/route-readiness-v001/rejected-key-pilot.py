"""Finite desktop key pulse through UE's Enhanced Input console interface.

Uses actual mapped key state, including an initial release cycle, so the normal
anti-held-button guard can observe a release. No guard, focus or physics edits.
"""
from pathlib import Path
import json
import os
import time
import traceback

H = Path('C:/Users/User/Desktop/seaplane-vr-game/artifacts/islands/island_02/route-readiness-v001')

def main(N, mode, run_id):
    U = N.U
    owner = json.loads((N.ROOT/'gates/aaa192-route-readiness-2/editor-process.json').read_text(encoding='utf-8-sig'))
    assert os.getpid() == owner['pid'] == 19468, 'Owned editor required'
    assert mode in ('KEY_RAMP', 'KEY_MOOR'), 'Declared bounded key only'
    assert not any(getattr(U, name, False) for name in ('_aaa192_key_active', '_lagoon_flight_review_active', '_island02_pilot_active', '_cosy_walk_active'))
    world = U.get_editor_subsystem(U.UnrealEditorSubsystem).get_game_world()
    assert world and 'UEDPIE_0_L_IslandJourney_V1' in world.get_path_name()
    pawns = U.GameplayStatics.get_all_actors_of_class(world, U.VRExplorerCharacter)
    planes = U.GameplayStatics.get_all_actors_of_class(world, U.SeaplaneJourneyAircraft)
    assert len(pawns) == len(planes) == 1
    pawn, plane = pawns[0], planes[0]
    assert pawn.is_flat_development_mode() and pawn.get_journey_state() == U.ExplorerState.SEATED
    model = plane.get_editor_property('flight_model')
    gangway = plane.get_editor_property('gangway')
    key = 'LeftMouseButton' if mode == 'KEY_RAMP' else 'M'
    out = H/run_id
    out.mkdir(exist_ok=False)

    def observe():
        t = model.get_telemetry()
        return dict(state=str(pawn.get_journey_state()), position_cm=N.xyz(plane.get_actor_location()),
                    gangway=str(gangway.get_gangway_state()), message=str(gangway.get_gangway_message()),
                    telemetry={n:t.get_editor_property(n) for n in ('controls_ready','engine_mode','engine_rpm','airspeed_mps','completed_simulation_time_seconds','saw_non_finite')})

    before = observe()
    assert before['telemetry']['controls_ready'] and before['telemetry']['airspeed_mps'] < 0.1
    assert before['telemetry']['engine_mode'] == 0 and before['telemetry']['engine_rpm'] == 0
    assert ('BOARD' if mode == 'KEY_RAMP' else 'STOWED') in before['gangway']
    # First ramp pulse is intentionally consumed by the release guard. After a
    # real key-release event and later input frames, the second press operates it.
    schedule = [(0, '+', ' 1'), (.25, '-', ''), (1, '+', ' 1'), (1.25, '-', '')] if mode == 'KEY_RAMP' else [(0, '+', ' 1'), (.25, '-', '')]
    record = dict(result='RUNNING', mode=mode, pid=os.getpid(), key=key, before=before, events=[], samples=[],
                  scope='Synthetic mapped desktop key events in production PIE; normal focus/release/readiness guards retained. Not human, packaged or headset acceptance.')
    state = dict(start=time.perf_counter(), game_start=U.GameplayStatics.get_time_seconds(world), index=0, last=-1, active=True, handle=None)
    U._aaa192_key_active = True

    def write():
        (out/'result.json').write_text(json.dumps(record, indent=2)+'\n')

    def command(sign, value):
        text = 'Input.'+sign+'key '+key+value
        U.SystemLibrary.execute_console_command(world, text)
        record['events'].append(dict(command=text, wall_seconds=time.perf_counter()-state['start'], game_seconds=U.GameplayStatics.get_time_seconds(world)-state['game_start']))

    def finish(error=None):
        if not state['active']: return
        state['active'] = False
        try: command('-', '')
        finally:
            U.unregister_slate_post_tick_callback(state['handle'])
            U._aaa192_key_active = False
        record.update(result='KEY_SEQUENCE_FAIL' if error else 'KEY_SEQUENCE_COMPLETE', error=error, after=observe())
        write()

    def tick(dt):
        try:
            elapsed = time.perf_counter()-state['start']
            now = observe()
            if pawn.get_journey_state() != U.ExplorerState.SEATED or not now['telemetry']['controls_ready']:
                finish('Normal state/readiness guard stopped input'); return
            if now['telemetry']['saw_non_finite']:
                finish('Non-finite simulation'); return
            if elapsed > 12:
                finish('Wall deadline'); return
            while state['index'] < len(schedule) and elapsed >= schedule[state['index']][0]:
                _, sign, value = schedule[state['index']]
                if mode == 'KEY_RAMP' and state['index'] == 2 and 'BOARD' not in now['gangway']:
                    record['events'].append(dict(second_press_skipped='First press already operated the ramp', wall_seconds=elapsed))
                else:
                    command(sign, value)
                state['index'] += 1
            if elapsed-state['last'] >= .2:
                record['samples'].append(dict(wall_seconds=elapsed, **now)); state['last']=elapsed; write()
            if elapsed >= 8: finish()
        except Exception: finish(traceback.format_exc())

    state['handle'] = U.register_slate_post_tick_callback(tick)
    write()
    return json.dumps(dict(result='RUNNING', receipt=str(out/'result.json')))
