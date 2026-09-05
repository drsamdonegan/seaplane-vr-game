"""Unreal MCP authoring of a separate populated gangway test map.

Only the copied PlayerStart pose/tag changes. Production remains byte-identical.
This fixture deliberately omits shore traversal and cannot satisfy G-JOURNEY.
"""
import importlib.util
import json
import os
from pathlib import Path
import re
import traceback
import unreal as U

ROOT = Path(__file__).resolve().parents[2]
CONTENT = ROOT/'unreal/SeaplaneVR/Content'
SOURCE = '/Game/SeaplaneVR/Maps/L_IslandJourney_V1'
DEST = '/Game/SeaplaneVR/Maps/L_JourneyGangwayFixture'
SOURCE_SHA = '494413d310db8fae4264edf704c8a40204eca6889697ee57178d10973e8ac5d3'
CREATE_RUN = 'p2-gangway-fixture-create-1'
ACCEPTED_RUN = 'p2-gangway-fixture-recover-2'
COPY_SHA = 'ee8897df75a49f97bad64efb3c71a66a684b9ed2848fde91fff7bdeb14262085'
RECOVERED_SHA = '934e2e11e6d5d1f490f74f04800b496394b21e9b90a1c8f2082834472a662e5c'


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT/path)
    value = importlib.util.module_from_spec(spec); spec.loader.exec_module(value)
    return value


def package_file(package): return CONTENT/(package[6:]+'.umap')


def canonical(value):
    # Save As renames world/actor paths; compare the same object graph by identity.
    return json.loads(json.dumps(value).replace(DEST, SOURCE).replace(
        '.L_JourneyGangwayFixture:', '.L_IslandJourney_V1:'))


def without_start(value):
    value = canonical(value)
    value['actors'] = {k:v for k,v in value['actors'].items() if v['class'] != '/Script/Engine.PlayerStart'}
    return value


def main(mode, run_id):
    A = module('_gangway_assets', 'scripts/game/instruments/unreal_assets.py')
    N = module('_gangway_navigation', 'scripts/game/make_navigation_scene.py')
    O = module('_gangway_world', 'scripts/game/assign_production_cockpit.py')
    P = module('_gangway_spawn_probe', 'scripts/game/probe_journey_spawn.py')
    A.require(mode in ('PREFLIGHT', 'CREATE', 'RECOVER', 'AUDIT'), 'Unsupported gangway fixture mode')
    A.require(re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,79}', run_id or ''), 'Safe unique run required')
    run = ROOT/'gates/mcp'/run_id
    A.require(not run.exists(), 'Retain earlier evidence'); run.mkdir(parents=True)
    report = {'schema':'journey-gangway-fixture-v1', 'mode':mode, 'run_id':run_id,
              'pid':os.getpid(), 'result':'FAIL', 'mutation_started':False,
              'whole_game_acceptance':False, 'source_map':SOURCE, 'map':DEST}
    def write(name, value): (run/name).write_text(json.dumps(value, indent=2)+'\n', encoding='utf-8')
    try:
        N.clean(U)
        A.require(Path(U.Paths.project_dir()).resolve() == (ROOT/'unreal/SeaplaneVR').resolve(), 'Wrong project')
        world = N.world(U)
        A.require(world.get_outermost().get_path_name() == (DEST if mode == 'AUDIT' else SOURCE), 'Wrong loaded map')
        A.require(A.sha(package_file(SOURCE)) == SOURCE_SHA, 'Production baseline changed')
        protected = A.files()
        bound = [Path(__file__), ROOT/'unreal/SeaplaneVR/Binaries/Win64/UnrealEditor-SeaplaneVR.dll',
                 ROOT/'unreal/SeaplaneVR/Binaries/Win64/UnrealEditor-SeaplaneVRTests.dll']
        report['input_sha256'] = {str(p.relative_to(ROOT)):A.sha(p) for p in bound}
        actors = list(U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors())
        def one(cls):
            values = [a for a in actors if isinstance(a, cls)]
            A.require(len(values) == 1, 'Exactly one '+str(cls)+' required'); return values[0]
        plane, gangway, start = one(U.SeaplaneJourneyAircraft), one(U.SeaplaneGangway), one(U.PlayerStart)
        A.require(plane.get_editor_property('gangway') == gangway and gangway.get_editor_property('aircraft') == plane,
                  'Actual bidirectional gangway binding required')
        physics = plane.get_editor_property('physics_body').get_world_transform()
        approach = plane.get_editor_property('approach_in_physics')
        target = physics.transform_location(approach.translation) + U.Vector(0,0,2)
        defaults = U.get_default_object(U.VRExplorerCharacter)
        capsule = defaults.get_editor_property('capsule_component')
        radius, height = capsule.get_unscaled_capsule_radius(), capsule.get_unscaled_capsule_half_height()
        A.require(radius == 30 and height == 88, 'Review changed explorer capsule')
        hit = U.SystemLibrary.capsule_trace_single_by_profile(world, target, target-U.Vector(0,0,15),
            radius, height, U.Name('Pawn'), False, [start], U.DrawDebugTrace.NONE, False)
        floor = P.hit_record(U, hit)
        overlaps = U.SystemLibrary.capsule_overlap_components(world,target,radius,height,
            [U.ObjectTypeQuery.ECC_WORLD_STATIC,U.ObjectTypeQuery.ECC_WORLD_DYNAMIC,
             U.ObjectTypeQuery.ECC_PHYSICS_BODY,U.ObjectTypeQuery.ECC_PAWN], U.PrimitiveComponent,[start])
        blockers = [c.get_path_name() for c in overlaps or []
                    if c.get_collision_response_to_channel(U.CollisionChannel.ECC_PAWN)==U.CollisionResponseType.ECR_BLOCK]
        report.update(target_cm=P.xyz(target), floor=floor, pawn_blockers=blockers,
                      plane=plane.get_path_name(), gangway=gangway.get_path_name(), start=start.get_path_name(),
                      actor_count=len(actors), production_sha256=SOURCE_SHA)
        A.require(floor['blocking_hit'] and not floor['initial_overlap']
                  and floor['impact_normal'][2]>=defaults.get_editor_property('character_movement').get_walkable_floor_z()
                  and not blockers, 'Near-approach candidate lacks clear supported editor capsule')
        before = O.observe(U,N); write('world-before.json',before)
        if mode in ('PREFLIGHT','CREATE'):
            A.require(not package_file(DEST).exists() and not U.EditorAssetLibrary.does_asset_exist(DEST), 'New fixture destination required')
        if mode == 'CREATE':
            A.require(run_id == CREATE_RUN, 'Pinned first creation run required')
            report['mutation_started'] = True
            A.require(U.EditorLoadingAndSavingUtils.save_map(world,DEST), 'Separate map Save As failed')
        if mode == 'RECOVER':
            failed = json.loads((ROOT/'gates/mcp'/CREATE_RUN/'result.json').read_text(encoding='utf-8'))
            A.require(run_id == ACCEPTED_RUN and failed['result']=='FAIL'
                      and failed['error']=='Save As did not select copied world'
                      and A.sha(package_file(DEST))==COPY_SHA, 'Exact retained partial copy required')
            report['mutation_started'] = True
        if mode in ('CREATE','RECOVER'):
            A.require(U.EditorLoadingAndSavingUtils.load_map(DEST), 'Loading separate fixture failed')
            A.require(N.world(U).get_outermost().get_path_name()==DEST, 'Copied world not selected')
            copied = O.observe(U,N); write('world-copied.json',copied)
            N.C.equal(canonical(copied),canonical(before),'Complete saved copy before moving start')
            # Reacquire after Save As; no native object handle is assumed to survive.
            actors = list(U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors())
            start = one(U.PlayerStart)
            A.require(start.set_actor_location(target,False,False), 'Copied start movement failed')
            start.set_editor_property('tags',[U.Name('JourneyClientStart')])
            A.require(U.EditorLoadingAndSavingUtils.save_map(N.world(U),DEST), 'Modified fixture save failed')
        after = O.observe(U,N); write('world-after.json',after)
        if mode == 'AUDIT':
            created = json.loads((ROOT/'gates/mcp'/ACCEPTED_RUN/'result.json').read_text(encoding='utf-8'))
            # Recovery2 saved the intended map and passed full outside-start comparison,
            # then Python's Vector.equals overload rejected its tolerance argument.
            # Verify that exact saved partial artifact in a fresh editor; never re-save it.
            A.require(created['result']=='FAIL' and created['mutation_started']
                      and created['error']=='equals() takes at most 1 argument (2 given)'
                      and created['pid']!=os.getpid(), 'Exact saved recovery/fresh process required')
            A.require(A.sha(package_file(DEST))==RECOVERED_SHA, 'Saved fixture hash changed')
            previous = json.loads((ROOT/'gates/mcp'/ACCEPTED_RUN/'world-after.json').read_text(encoding='utf-8'))
            N.C.equal(after,previous,'Fresh full fixture world')
        else:
            N.C.equal(without_start(after),without_start(before),'All world state outside copied PlayerStart')
        if mode != 'PREFLIGHT':
            A.require(max(abs(a-b) for a,b in zip(P.xyz(start.get_actor_location()),P.xyz(target)))<=0.001
                      and [str(t) for t in start.get_editor_property('tags')]==['JourneyClientStart'], 'Fixture start readback differs')
        after_files = A.files()
        allowed = {str(package_file(DEST).relative_to(CONTENT))} if mode in ('CREATE','RECOVER') else set()
        A.require({k:v for k,v in protected.items() if k not in allowed}=={k:v for k,v in after_files.items() if k not in allowed}, 'Other Content changed')
        A.require(A.sha(package_file(SOURCE))==SOURCE_SHA,'Production map was modified')
        N.clean(U)
        A.require(all(A.sha(ROOT/p)==h for p,h in report['input_sha256'].items()), 'Authoring inputs changed during audit')
        report.update(result='SAVED_VERIFIED' if mode in ('CREATE','RECOVER') else 'VERIFIED', protected_unchanged=True,
                      map_sha256=A.sha(package_file(DEST)) if package_file(DEST).exists() else None,
                      limits=['Editor query support only; native client verifies actual floor/physics',
                              'Near-aircraft test start; production shore route remains required'])
    except Exception as error:
        report.update(error=str(error),traceback=traceback.format_exc())
    write('result.json',report)
    A.require(report['result']!='FAIL',report.get('error','Fixture failed')+'; '+str(run/'result.json'))
    return json.dumps(report)
