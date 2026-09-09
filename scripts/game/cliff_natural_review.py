"""Serial Unreal MCP isolation of repeated cliff scans; no saved scene edits."""
from pathlib import Path
import copy, gzip, importlib.util, json, os, re, traceback
import unreal as U

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / 'gates/mcp/pier-distance-fresh-audit-1'
STATE = ROOT / 'gates/cliff-natural/review-state.json'


def module(name, file):
    spec = importlib.util.spec_from_file_location(name, ROOT / 'scripts/game' / file)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def main(mode, run_id):
    W = module('_natural_world', 'water_discontinuity.py')
    A, S, N, O, F = W.A, W.S, W.N, W.O, W.F
    S.require(mode in ['INSPECT', 'HIDE_SCANS', 'RESTORE', 'CLOSE'], 'Fixed review operation')
    S.require(re.fullmatch('[a-z0-9-]{1,70}', run_id), 'Safe receipt name')
    out = ROOT / 'gates/mcp' / run_id
    S.require(not out.exists(), 'Preserve previous evidence')
    out.mkdir(parents=True)
    result = dict(result='FAIL', mode=mode, pid=os.getpid(), saved=False)
    try:
        level = U.get_editor_subsystem(U.LevelEditorSubsystem)
        S.require(N.world(U).get_outermost().get_path_name() == S.MAP and not level.is_in_play_in_editor(), 'Production editor')
        baseline = json.loads(gzip.decompress((BASE / 'world-after.json.gz').read_bytes()))
        pins = S.read(BASE / 'result.json')['packages']
        S.require(A.packages() == pins and not O.dirty_package_names(U), 'Clean saved baseline')
        actors = N.actors(U)[0]
        selected = [a for a in actors.values() if a.get_actor_label().startswith('EF3_Scan_SM_ScannedLagoon_')]
        S.require(len(selected) == 3, 'Exactly three known scan groups')
        state = S.read(STATE) if STATE.exists() else None

        def verify(hidden):
            observed = O.observe(U, N)
            expected = copy.deepcopy(baseline)
            if hidden:
                for actor in selected:
                    row = expected['actors'][actor.get_path_name()]['components'][actor.static_mesh_component.get_path_name()]
                    row.update(visible=False, cast_shadow=False, observable_render_eligible=False)
            S.compare_world(observed, expected, N.C)
            S.require(A.packages() == pins and not O.dirty_package_names(U), 'Saved data preserved')
            return observed

        if mode == 'INSPECT':
            S.require(state is None, 'Inspect once')
            before = verify(False)
            state = dict(pid=os.getpid(), stage='INSPECTED', game_view=bool(level.editor_get_game_view()))
            level.editor_set_game_view(True)
            result['groups'] = [dict(actor=a.get_path_name(), label=a.get_actor_label(), mesh=a.static_mesh_component.static_mesh.get_path_name()) for a in selected]
        else:
            S.require(state and state['pid'] == os.getpid(), 'Same inspected editor')
            before = verify(state['stage'] == 'HIDDEN')
            if mode == 'HIDE_SCANS':
                S.require(state['stage'] == 'INSPECTED', 'Single diagnostic comparison')
                for actor in selected:
                    actor.static_mesh_component.set_visibility(False)
                    actor.static_mesh_component.set_cast_shadow(False)
                state['stage'] = 'HIDDEN'
            elif mode == 'RESTORE':
                S.require(state['stage'] == 'HIDDEN', 'Restore existing comparison')
                for actor in selected:
                    actor.static_mesh_component.set_visibility(True)
                    actor.static_mesh_component.set_cast_shadow(True)
                state['stage'] = 'RESTORED'
            elif mode == 'CLOSE':
                S.require(state['stage'] == 'RESTORED', 'Restore before closing')
                level.editor_set_game_view(state['game_view'])
        F.world_file(out / 'world-before.json.gz', before)
        F.world_file(out / 'world-after.json.gz', verify(state['stage'] == 'HIDDEN'))
        STATE.parent.mkdir(parents=True, exist_ok=True)
        F.write(STATE, state)
        result.update(result='CLIFF_NATURAL_' + mode + '_PASS', actors=len(baseline['actors']), packages=len(pins), dirty_after=O.dirty_package_names(U))
        if mode == 'CLOSE':
            U.SystemLibrary.execute_console_command(N.world(U), 'QUIT_EDITOR')
    except Exception as error:
        result.update(error=str(error), traceback=traceback.format_exc())
    F.write(out / 'result.json', result)
    S.require(result['result'] != 'FAIL', result.get('error', 'Review failed'))
    return json.dumps(dict(result=result['result'], pid=result['pid'], receipt=str(out / 'result.json')))
