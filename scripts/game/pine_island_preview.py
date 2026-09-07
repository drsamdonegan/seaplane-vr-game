"""Serial MCP comparison of three saved trees in one temporary island position."""
from pathlib import Path
import copy
import gzip
import importlib.util
import json
import math
import os
import re
import traceback
import unreal as U

ROOT = Path(__file__).resolve().parents[2]
PROFILE = ROOT / 'scripts/game/pine_island_preview.json'
LABEL = 'Pine_Island_Review_Transient'


def module(name, file):
    spec = importlib.util.spec_from_file_location(name, ROOT / 'scripts/game' / file)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


S = module('_pine_preview_shared', 'environment_shore_rocks.py')
N = module('_pine_preview_world', 'make_navigation_scene.py')
O = module('_pine_preview_observer', 'assign_production_cockpit.py')
Q = module('_pine_preview_query', 'probe_journey_spawn.py')


def write(path, value):
    path.write_text(json.dumps(value, indent=2, default=str), encoding='utf-8')


def world_file(path, value):
    with gzip.open(path, 'wt', encoding='utf-8') as stream:
        json.dump(value, stream)


def main(mode, run_id):
    S.require(mode in ['INSPECT', 'BEGIN', 'REPAIRED', 'REJECTED', 'ACCEPTED',
                       'LOD0', 'LOD1', 'LOD2', 'LOD3', 'AUTO', 'ALIGN', 'CAMERAS', 'FINISH',
                       'ALPHA_INSPECT','ALPHA_CREATE','ALPHA_APPLY','ALPHA_RESTORE',
                       'COVERAGE_CREATE','COVERAGE_APPLY','COVERAGE_RESTORE','COVERAGE_STATUS','COVERAGE_REFINE',
                       'HIDE','SHOW','SAVED_AUDIT'], 'Fixed preview mode required')
    S.require(re.fullmatch('[A-Za-z0-9_-]{1,70}', run_id), 'Safe fresh run ID required')
    out = ROOT / 'gates/mcp' / run_id
    S.require(not out.exists(), 'Preserve earlier evidence')
    out.mkdir(parents=True)
    result = {'result': 'FAIL', 'mode': mode, 'pid': os.getpid(),
              'production_rollout': False, 'AAA_accepted': False}
    try:
        p = S.read(PROFILE)
        S.require(p['phase'] == 'ISOLATED_SAVED_ASSET_REVIEW' and not p['save_production'], 'Isolated preview only')
        result['profile_sha256'] = S.sha(PROFILE)
        result['helper_sha256'] = S.sha(Path(__file__))
        world = N.world(U)
        level = U.get_editor_subsystem(U.LevelEditorSubsystem)
        actors = U.get_editor_subsystem(U.EditorActorSubsystem)
        S.require(world.get_outermost().get_path_name() == S.MAP and not level.is_in_play_in_editor(), 'Production editor without PIE required')
        result['dirty_before'] = O.dirty_package_names(U)
        S.require(set(result['dirty_before']) <= ({S.MAP} if mode != 'INSPECT' else set()), 'Unexpected dirty packages')
        # EditorActorSubsystem intentionally excludes RF_Transient actors.
        # Use the same full-world inventory as the protected scene observer.
        all_actors, _ = N.actors(U)
        candidates = [a for a in all_actors.values() if a.get_actor_label() == LABEL]
        S.require(len(candidates) <= 1, 'Ambiguous preview owner')
        before = O.observe(U, N)
        baseline = json.loads(gzip.decompress((ROOT / p['baseline_world']).read_bytes()))
        protected = copy.deepcopy(before)
        for actor in candidates:
            protected['actors'].pop(actor.get_path_name())
        result['inventory_before'] = {'total':len(before['actors']),
            'preview':[a.get_path_name() for a in candidates],
            'unexpected':sorted(set(protected['actors'])-set(baseline['actors'])),
            'missing':sorted(set(baseline['actors'])-set(protected['actors']))}
        S.compare_world(protected, baseline, N.C)
        world_file(out / 'world-before.json.gz', before)
        result['protected_actors'] = len(protected['actors'])
        result['game_view_before'] = level.editor_get_game_view()
        result['selection_before'] = [a.get_path_name() for a in actors.get_selected_level_actors()]
        # Loaded package hashes bind the three exact saved assets under review.
        meshes = {}
        result['meshes'] = {}
        for role, path in p['meshes'].items():
            mesh = U.load_asset(path)
            S.require(isinstance(mesh, U.StaticMesh), 'Missing saved tree: ' + role)
            package = ROOT / 'unreal/SeaplaneVR/Content' / (path.removeprefix('/Game/') + '.uasset')
            S.require(S.sha(package) == p['mesh_sha256'][role], 'Saved tree changed: ' + role)
            meshes[role] = mesh
            bounds = mesh.get_bounds()
            result['meshes'][role] = {'path': mesh.get_path_name(), 'lods': mesh.get_num_lods(),
                'triangles': [mesh.get_num_triangles(i) for i in range(mesh.get_num_lods())],
                'bounds': str(bounds), 'sha256': S.sha(package)}
        if mode == 'SAVED_AUDIT':
            S.require(not candidates and not result['dirty_before'], 'Clean saved scene audit required')
            alpha = module('_pine_opacity_control','pine_opacity_control.py')
            result['saved_assets'] = alpha.audit_saved()
        elif mode == 'INSPECT':
            S.require(not candidates, 'Inspect the pristine preview before beginning')
            result['api'] = {'spawn': actors.spawn_actor_from_class.__doc__,
                'forced_lod': U.StaticMeshComponent.set_forced_lod_model.__doc__}
            ground_actors = [a for a in actors.get_all_level_actors()
                            if any('SM_NAV_' in str(c.static_mesh) for c in a.get_components_by_class(U.StaticMeshComponent))]
            ignored = [a for a in actors.get_all_level_actors() if a not in ground_actors]
            result['survey'] = []
            for x, y in p['survey_xy_cm']:
                hit = U.SystemLibrary.line_trace_single_by_profile(world, U.Vector(x,y,20000), U.Vector(x,y,-200),
                    U.Name('PhysicsActor'), True, ignored, U.DrawDebugTrace.NONE, False)
                result['survey'].append({'xy_cm': [x,y], 'hit': Q.hit_record(U,hit)})
        elif mode == 'CAMERAS':
            views = S.read(ROOT / 'gates/pine-island-preview/camera-survey.json')['views']
            S.require(len(views) <= 8 and len(candidates) == 1, 'Bounded live preview camera survey required')
            ground_actors = [a for a in actors.get_all_level_actors()
                            if any('SM_NAV_' in str(c.static_mesh) for c in a.get_components_by_class(U.StaticMeshComponent))]
            ignored = [a for a in all_actors.values() if a not in ground_actors]
            target = candidates[0].get_actor_location() + U.Vector(0,0,350)
            result['camera_survey'] = []
            for view in views:
                x,y,z = [view['location'][axis] for axis in ['x','y','z']]
                S.require(all(math.isfinite(v) and abs(v) < 500000 for v in [x,y,z]), 'Bounded finite camera point required')
                ground = U.SystemLibrary.line_trace_single_by_profile(world,U.Vector(x,y,20000),U.Vector(x,y,-200),
                    U.Name('PhysicsActor'),True,ignored,U.DrawDebugTrace.NONE,False)
                sight = U.SystemLibrary.line_trace_single_by_profile(world,U.Vector(x,y,z),target,
                    U.Name('PhysicsActor'),True,ignored,U.DrawDebugTrace.NONE,False)
                g,los = Q.hit_record(U,ground),Q.hit_record(U,sight)
                result['camera_survey'].append({'name':view['name'],'camera_cm':[x,y,z],
                    'ground':g,'sightline':los,'eye_above_ground_cm':z-g['impact_point_cm'][2] if g['blocking_hit'] else None,
                    'unobstructed_above_terrain':not los['blocking_hit'] and (not g['blocking_hit'] or z-g['impact_point_cm'][2] > 30)})
        elif mode == 'BEGIN':
            S.require(not candidates and not result['dirty_before'], 'One clean preview begin required')
            survey = S.read(ROOT / 'gates/mcp' / p['inspect_run_id'] / 'result.json')
            S.require(survey['result'] == 'PINE_ISLAND_INSPECT_PASS' and survey['pid'] == os.getpid(), 'Current native inspection required')
            hit = next(row['hit'] for row in survey['survey'] if row['xy_cm'] == p['xy_cm'])
            S.require(hit['blocking_hit'] and hit['impact_normal'][2] > .85 and hit['impact_point_cm'][2] > 10, 'Supported flat shore point required')
            state_file = ROOT / p['state_file']
            S.require(not state_file.exists(), 'Previous preview session must be finished')
            state = {'pid': os.getpid(), 'game_view': result['game_view_before'],
                     'selection': result['selection_before'], 'profile_sha256': result['profile_sha256'],
                     'ground_hit': hit, 'finished': False}
            write(state_file, state)
            z = hit['impact_point_cm'][2] - p['root_sink_cm']
            actor = actors.spawn_actor_from_class(U.StaticMeshActor, U.Vector(*p['xy_cm'],z),
                U.Rotator(pitch=0,yaw=p['yaw'],roll=0), True)
            S.require(actor, 'Transient preview spawn failed')
            state['actor'] = actor.get_path_name()
            write(state_file, state)
            actor.set_actor_label(LABEL, False)
            component = actor.get_component_by_class(U.StaticMeshComponent)
            component.set_mobility(U.ComponentMobility.MOVABLE)
            component.set_collision_enabled(U.CollisionEnabled.NO_COLLISION)
            S.require(component.set_static_mesh(meshes['REPAIRED']), 'Preview mesh setter failed')
            actor.set_actor_scale3d(U.Vector(*([p['uniform_scale']] * 3)))
            component.set_forced_lod_model(1)
            actors.clear_actor_selection_set()
            level.editor_set_game_view(True)
            candidates = [actor]
        else:
            state = S.read(ROOT / p['state_file'])
            S.require(not state['finished'] and state['pid'] == os.getpid(), 'Live owned preview required')
            S.require(state['profile_sha256'] == result['profile_sha256'], 'Preview profile changed mid-session')
            S.require(len(candidates) == 1 and candidates[0].get_path_name() == state['actor'], 'Exact preview actor required')
            actor = candidates[0]
            component = actor.get_component_by_class(U.StaticMeshComponent)
            S.require(component.static_mesh.get_path_name() in [m.get_path_name() for m in meshes.values()], 'Unexpected preview mesh')
            if mode.startswith('ALPHA_') or mode.startswith('COVERAGE_'):
                alpha = module('_pine_opacity_control','pine_opacity_control.py')
                result['alpha_control'] = alpha.main(mode,component)
            elif mode in meshes:
                S.require(not list(component.get_editor_property('override_materials')), 'Restore diagnostic material before mesh comparisons')
                S.require(component.set_static_mesh(meshes[mode]), 'Preview comparison mesh setter failed')
                component.set_forced_lod_model(1)
            elif mode.startswith('LOD') or mode == 'AUTO':
                component.set_forced_lod_model(0 if mode == 'AUTO' else int(mode[-1]) + 1)
            elif mode in ['HIDE','SHOW']:
                component.set_visibility(mode=='SHOW')
            elif mode == 'ALIGN':
                actor.set_actor_location_and_rotation(actor.get_actor_location(),
                    U.Rotator(pitch=0,yaw=p['yaw'],roll=0),False,True)
            elif mode == 'FINISH':
                S.require(actors.destroy_actor(actor), 'Owned transient removal failed')
                candidates = []
                level.editor_set_game_view(state['game_view'])
                by_path = {a.get_path_name(): a for a in actors.get_all_level_actors()}
                actors.set_selected_level_actors([by_path[path] for path in state['selection']])
                state['finished'] = True
                write(ROOT / p['state_file'], state)
        after = O.observe(U, N)
        protected = copy.deepcopy(after)
        result['preview'] = []
        for actor in candidates:
            component = actor.get_component_by_class(U.StaticMeshComponent)
            row = protected['actors'].pop(actor.get_path_name())
            up, forward = actor.get_actor_up_vector(), actor.get_actor_forward_vector()
            observed_up = [up.x,up.y,up.z]
            observed_forward = [forward.x,forward.y,forward.z]
            yaw = math.radians(p['yaw'])
            S.require(max(abs(a-b) for a,b in zip(observed_up,[0,0,1])) < 1e-6
                and max(abs(a-b) for a,b in zip(observed_forward,[math.cos(yaw),math.sin(yaw),0])) < 1e-6,
                'Temporary tree rotation basis differs from the intended upright yaw')
            result['preview'].append({'observed': row, 'forced_lod_model': component.get_editor_property('forced_lod_model'),
                'up_vector':observed_up,'forward_vector':observed_forward})
        S.compare_world(protected, baseline, N.C)
        world_file(out / 'world-after.json.gz', after)
        result['dirty_after'] = O.dirty_package_names(U)
        S.require(set(result['dirty_after']) <= {S.MAP}, 'Unexpected asset dirtiness')
        result['game_view_after'] = level.editor_get_game_view()
        result['result'] = 'PINE_ISLAND_' + mode + '_PASS'
    except Exception as error:
        result.update(error=str(error), traceback=traceback.format_exc())
    write(out / 'result.json', result)
    S.require(result['result'] != 'FAIL', result.get('error', 'Preview failed'))
    return json.dumps({'result': result['result'], 'receipt': str(out / 'result.json'),
                       'pid': result['pid'], 'production_rollout': False})
