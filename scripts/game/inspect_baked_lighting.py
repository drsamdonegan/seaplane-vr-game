"""Read-only post-bake inspection; install in scripts/game after the owned job exits."""
from pathlib import Path
import gzip, importlib.util, json, os, re, traceback
import unreal as U

ROOT = Path(__file__).resolve().parents[2]
RUN = ROOT / 'gates/lighting-bake/cl1-current-map-1'
MAP = '/Game/SeaplaneVR/Maps/L_IslandJourney_V1'


def module(name, filename):
    spec = importlib.util.spec_from_file_location(name, ROOT / 'scripts/game' / filename)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def main(run_id):
    W = module('_bake_review_shared', 'water_discontinuity.py')
    A, S, N, O, F = W.A, W.S, W.N, W.O, W.F
    S.require(re.fullmatch('[a-z0-9-]{1,70}', run_id), 'Safe fresh inspection ID required')
    out = ROOT / 'gates/mcp' / run_id
    S.require(not out.exists(), 'Preserve previous inspection')
    out.mkdir(parents=True)
    result = dict(result='FAIL', pid=os.getpid(), AAA_accepted=False, observation_errors=[])
    try:
        terminal = S.read(RUN / 'process-exit.json')
        S.require(terminal['pid'] == 12484, 'Exact owned commandlet must have exited')
        result['commandlet_exit'] = terminal
        level = U.get_editor_subsystem(U.LevelEditorSubsystem)
        S.require(N.world(U).get_outermost().get_path_name() == MAP and not level.is_in_play_in_editor(), 'Current production editor without PIE required')
        S.require(not O.dirty_package_names(U), 'Clean loaded scene required')
        preflight = S.read(RUN / 'preflight.json')
        baseline = ROOT / preflight['native_baseline']
        before = O.observe(U, N)
        F.world_file(out / 'world-before.json.gz', before)
        S.compare_world(before, json.loads(gzip.decompress((baseline / 'world-after.json.gz').read_bytes())), N.C)
        packages = A.packages()
        old = preflight['packages']
        changed = sorted(k for k in old if k in packages and old[k] != packages[k])
        added, removed = sorted(set(packages)-set(old)), sorted(set(old)-set(packages))
        result['package_changes'] = dict(changed=changed, added=added, removed=removed)
        S.require(not removed and set(changed) <= {'SeaplaneVR/Maps/L_IslandJourney_V1.umap'} and set(added) <= {'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset'}, 'Only the current map and its new lighting registry may change')
        result['packages'] = packages
        lighting = module('_bake_review_rig', 'environment_lighting_finish.py').inspect()
        old_lighting = S.read(ROOT / 'gates/mcp/final-prebake-current-lighting-1/result.json')['after']
        N.C.equal(lighting, old_lighting, 'Global rig, exposure, fog and materials must remain unchanged')
        result['lighting'] = lighting
        result['registries'], result['textures'], result['pilot_views'] = [], [], []

        def prop(obj, key):
            try:
                value = obj.get_editor_property(key)
                return value if isinstance(value, (str, int, float, bool)) else str(value)
            except Exception as error:
                result['observation_errors'].append(dict(object=U.Object.get_path_name(obj), property=key, error=str(error)))
                return None

        for obj in U.ObjectIterator(U.Object):
            path = U.Object.get_path_name(obj)
            if not path.startswith(MAP):
                continue
            cls = U.Object.get_class(obj)
            if U.Object.get_name(cls) == 'MapBuildDataRegistry':
                result['registries'].append(dict(path=path, quality=prop(obj, 'level_lighting_quality')))
            if isinstance(obj, U.Texture2D):
                result['textures'].append(dict(path=path, size=[obj.blueprint_get_size_x(), obj.blueprint_get_size_y()], lod_group=prop(obj, 'lod_group'), compression=prop(obj, 'compression_settings'), srgb=prop(obj, 'srgb'), never_stream=prop(obj, 'never_stream')))
        for actor in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors():
            if isinstance(actor, U.SeaplaneJourneyAircraft):
                eye = actor.get_editor_property('seat_eye_in_physics')
                physics = actor.get_editor_property('physics_body').get_world_transform()
                composed = U.MathLibrary.compose_transforms(eye, physics)
                result['pilot_views'].append(dict(actor=actor.get_path_name(), local=N.A.transform(eye), world=N.A.transform(composed)))
        U.log('POST_BAKE_DIAGNOSTICS_BEGIN ' + run_id)
        for command in ['DumpUnbuiltLightInteractions', 'ListTextures -CSV']:
            U.SystemLibrary.execute_console_command(N.world(U), command)
        U.log('POST_BAKE_DIAGNOSTICS_END ' + run_id)
        S.compare_world(O.observe(U, N), before, N.C)
        S.require(A.packages() == packages and not O.dirty_package_names(U), 'Read-only review must preserve all packages')
        F.world_file(out / 'world-after.json.gz', before)
        result.update(result='POST_BAKE_INSPECTION_COMPLETE', actors=len(before['actors']), dirty=[])
    except Exception as error:
        result.update(error=str(error), traceback=traceback.format_exc())
    F.write(out / 'result.json', result)
    S.require(result['result'] != 'FAIL', result.get('error', 'Post-bake inspection failed'))
    return json.dumps(dict(result=result['result'], receipt=str(out / 'result.json'), pid=result['pid'], textures=len(result['textures']), observation_errors=result['observation_errors'], AAA_accepted=False))
