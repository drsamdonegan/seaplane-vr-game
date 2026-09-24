"""Finite native camera A/B; restores every tree binding, pose and editor camera."""
from pathlib import Path
import gzip
import json
import math
import os
import time
import traceback

KEY = '_island02_tree_prototype_comparison'


def start(N, T, cfg, run_id, out):
    U = N.U
    if getattr(U, KEY, {}).get('active'):
        raise RuntimeError('A tree comparison is already running')
    world = N.clean_world()
    terrain = T.read(N.ROOT / 'scripts/game/new_island_massing_v11.json')
    preservation, before = N.preserve_home(terrain, True)
    (out / 'world-before.json.gz').write_bytes(gzip.compress(json.dumps(before).encode()))
    targets = []
    for actor, component, variant in T.groups(N, cfg):
        replacement = U.load_asset(cfg['native_directory'] + '/' + variant['name'])
        if not isinstance(replacement, U.StaticMesh):
            raise RuntimeError('Verified native prototype required')
        baseline = U.load_asset(cfg['review_baseline_directory'] + '/' + variant['name']) if cfg.get('review_baseline_directory') else None
        if cfg.get('review_baseline_directory') and not isinstance(baseline, U.StaticMesh):
            raise RuntimeError('Declared comparison baseline required')
        targets.append(dict(component=component, mesh=component.static_mesh,
                            overrides=list(component.get_editor_property('override_materials')),
                            replacement=replacement, baseline=baseline,
                            poses=[N.pose(component.get_instance_transform(i, True)) for i in range(component.get_instance_count())]))
    isolated_neighbours = []
    if cfg.get('review_isolate_groups', False):
        target_paths = {t['component'].get_path_name() for t in targets}
        for actor in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors():
            if 'island_02:canopy_v2' not in [str(t) for t in actor.tags]:
                continue
            for component in actor.get_components_by_class(U.HierarchicalInstancedStaticMeshComponent):
                if component.get_path_name() not in target_paths:
                    isolated_neighbours.append((component, component.get_editor_property('visible')))
    editor = U.get_editor_subsystem(U.UnrealEditorSubsystem)
    level = U.get_editor_subsystem(U.LevelEditorSubsystem)
    original = editor.get_level_viewport_camera_info()
    game = level.editor_get_game_view()
    perf = U.get_default_object(U.load_class(None, '/Script/UnrealEd.EditorPerformanceSettings'))
    throttle = perf.get_editor_property('bThrottleCPUWhenNotForeground')
    views = T.read(N.ROOT / 'scripts/game/new_island_art_views.json')['views']
    first = next(t for t in targets if t['mesh'].get_name() == 'SM_Veg_broadleaf_a_00')['poses'][0]['location_cm']
    ox, oy, oz = terrain['world_transform']['location_cm']
    angle = math.radians(terrain['world_transform']['yaw_deg'])
    x = ((first[0]-ox)*math.cos(angle) + (first[1]-oy)*math.sin(angle))/100
    y = (-(first[0]-ox)*math.sin(angle) + (first[1]-oy)*math.cos(angle))/100
    z = (first[2]-oz)/100
    dx, dy = -x, 161-y
    length = math.hypot(dx, dy)
    dx, dy = dx/length, dy/length
    close_distance = cfg.get('review_close_distance_m', 18)
    views['tree_close'] = dict(position=[x+dx*close_distance, y+dy*close_distance, z+5], target=[x, y, z+4])
    views['tree_distance'] = dict(position=[x+dx*65, y+dy*65, z+12], target=[x, y, z+4])
    terrain['review_cameras_local_m'] = views
    order = [(view, candidate) for view in cfg.get('review_views', ('whole_island', 'inner_wall', 'tree_close', 'tree_distance'))
             for candidate in (False, True)]
    result = dict(result='RUNNING', pid=os.getpid(), mode='TREE_COMPARE', frames=[],
                  original_map_sha256=cfg['expected_map_sha256'], preservation=preservation,
                  changed_instances=sum(len(t['poses']) for t in targets), views=views,
                  temporarily_hidden_neighbour_groups=len(isolated_neighbours),
                  baseline_directory=cfg.get('review_baseline_directory', 'Original saved scene'),
                  scope='Temporary native tree-group camera A/B, not played movement or final art acceptance.')
    state = dict(active=True, started=time.perf_counter(), handle=None, in_tick=False,
                 stage=-1, phase='advance', frame=None, result=result, out=out)
    setattr(U, KEY, state)

    def swap(candidate, restore=False):
        for t in targets:
            component = U.load_object(None, t['component'].get_path_name())
            selected = t['mesh'] if restore else (t['replacement'] if candidate else (t['baseline'] or t['mesh']))
            use_asset_materials = selected != t['mesh']
            component.set_static_mesh(selected)
            slots = len(selected.get_editor_property('static_materials'))
            if slots > len(t['overrides']):
                raise RuntimeError('Candidate has more roles than the inspected override array')
            materials = ([selected.get_material(i) for i in range(slots)] +
                         [None] * (len(t['overrides'])-slots)) if use_asset_materials else t['overrides']
            if len(t['overrides']) != 4:
                raise RuntimeError('This comparison requires the inspected four-slot originals')
            # SetMaterial does not invoke component PostEditChange reconstruction.
            # Setting the whole reflected override array reinstances Blueprint
            # components and invalidates retained wrappers (failed comparison1).
            for index, material in enumerate(materials):
                component.set_material(index, material)
            if component.static_mesh != selected:
                raise RuntimeError('Live tree mesh switch failed')
            if list(component.get_editor_property('override_materials')) != materials:
                raise RuntimeError('Live tree material switch failed')

    def finish(error=None):
        if not state['active']:
            return
        state['active'] = False
        if state['handle'] is not None:
            U.unregister_slate_post_tick_callback(state['handle'])
        failures = []
        try:
            swap(False, restore=True)
            for component, visible in isolated_neighbours:
                component.set_visibility(visible, False)
            perf.set_editor_property('bThrottleCPUWhenNotForeground', throttle)
            editor.set_level_viewport_camera_info(*original)
            level.editor_set_game_view(game)
            for t in targets:
                component = t['component']
                if component.static_mesh != t['mesh'] or list(component.get_editor_property('override_materials')) != t['overrides']:
                    raise RuntimeError('Tree binding restore differs')
                if [N.pose(component.get_instance_transform(i, True)) for i in range(component.get_instance_count())] != t['poses']:
                    raise RuntimeError('Tree instance poses changed')
            N.clean_world()
            restored, after = N.preserve_home(terrain, True)
            N.module('make_navigation_scene').C.equal(after, before, 'Restored tree-preview scene')
            (out / 'world-after.json.gz').write_bytes(gzip.compress(json.dumps(after).encode()))
        except Exception:
            failures.append(traceback.format_exc())
        result.update(result='TREE_COMPARE_RESTORED' if not error and not failures else 'FAIL',
                      error=error, restore_errors=failures, elapsed_seconds=time.perf_counter()-state['started'])
        N.write(out / 'result.json', result)

    state['finish'] = finish
    try:
        for component, _ in isolated_neighbours:
            component.set_visibility(False, False)
        perf.set_editor_property('bThrottleCPUWhenNotForeground', False)
        level.editor_set_game_view(True)

        def tick(delta):
            if state['in_tick'] or not state['active']:
                return
            state['in_tick'] = True
            try:
                now = time.perf_counter()
                if now-state['started'] > 150:
                    finish('Tree comparison watchdog')
                    return
                if state['phase'] == 'advance':
                    state['stage'] += 1
                    if state['stage'] == len(order):
                        finish()
                        return
                    view, candidate = order[state['stage']]
                    swap(candidate)
                    v = views[view]
                    pos = N.local_world(terrain, v['position'])
                    target = N.local_world(terrain, v['target'])
                    direction = target-pos
                    rot = U.Rotator(pitch=math.degrees(math.atan2(direction.z, math.hypot(direction.x, direction.y))),
                                    yaw=math.degrees(math.atan2(direction.y, direction.x)), roll=0)
                    editor.set_level_viewport_camera_info(pos, rot)
                    state.update(stage_started=now, phase='warmup')
                elif state['phase'] == 'warmup' and now-state['stage_started'] > 3:
                    view, candidate = order[state['stage']]
                    frame_out = out / (f'{state["stage"]:02d}-' + ('candidate-' if candidate else 'baseline-') + view)
                    frame_out.mkdir(exist_ok=False)
                    capture = N.capture_view(terrain, frame_out, view)
                    state.update(phase='capture', frame=Path(capture['image']))
                    result['frames'].append(dict(view=view, candidate=candidate, **capture))
                elif state['phase'] == 'capture' and state['frame'].exists():
                    with state['frame'].open('rb') as stream:
                        stream.seek(-12, 2)
                        tail = stream.read()
                    if tail == b'\x00\x00\x00\x00IEND\xaeB`\x82':
                        state['phase'] = 'advance'
            except Exception:
                finish(traceback.format_exc())
            finally:
                state['in_tick'] = False

        state['handle'] = U.register_slate_post_tick_callback(tick)
        N.write(out / 'result.json', result)
        return dict(result='RUNNING', receipt=str(out / 'result.json'), expected_frames=len(order))
    except Exception:
        finish(traceback.format_exc())
        raise
