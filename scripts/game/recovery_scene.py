"""Fixed Unreal MCP operation: one shore recovery marker and a separate test map.

The marker stores a canonical standing capsule centre, measured from native collision.
Runtime must repeat floor/body/head clearance; this editor receipt cannot accept gameplay.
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
PRODUCTION = '/Game/SeaplaneVR/Maps/L_IslandJourney_V1'
SOURCE = '/Game/SeaplaneVR/Maps/L_JourneyGangwayFixture'
DEST = '/Game/SeaplaneVR/Maps/L_JourneyRecoveryFixture'
BASELINES = {
    PRODUCTION: 'e7d4d95b76165ecdd3613b0e44a16b6892e68dd5b22bd0a1902df345f89ea259',
    SOURCE: '67342b71feaa9557113d0a28603160fb458f1e07ad24afbbf29a635be3b91a22',
}
TAG = 'seaplane-recovery:shore'
APPLY_RUN = 'p2-recovery-scene-apply-1'


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT/path)
    value = importlib.util.module_from_spec(spec); spec.loader.exec_module(value)
    return value


def package_file(package): return CONTENT/(package[6:]+'.umap')


def without_marker(value, copied=False):
    value = json.loads(json.dumps(value))
    value['actors'] = {k:v for k,v in value['actors'].items() if TAG not in v['tags']}
    if copied:
        value = json.loads(json.dumps(value).replace(DEST, SOURCE).replace(
            '.L_JourneyRecoveryFixture:', '.L_JourneyGangwayFixture:'))
    return value


def main(mode, run_id):
    A = module('_recovery_assets', 'scripts/game/instruments/unreal_assets.py')
    N = module('_recovery_navigation', 'scripts/game/make_navigation_scene.py')
    O = module('_recovery_world', 'scripts/game/assign_production_cockpit.py')
    P = module('_recovery_probe', 'scripts/game/probe_journey_spawn.py')
    A.require(mode in ('PREFLIGHT', 'APPLY', 'AUDIT'), 'Unsupported recovery scene mode')
    A.require(re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,79}', run_id or ''), 'Safe unique run required')
    run = ROOT/'gates/mcp'/run_id
    A.require(not run.exists(), 'Retain earlier evidence'); run.mkdir(parents=True)
    report = {'schema':'journey-recovery-scene-v1', 'mode':mode, 'run_id':run_id,
              'pid':os.getpid(), 'result':'FAIL', 'mutation_started':False,
              'whole_game_acceptance':False, 'production_map':PRODUCTION, 'map':DEST}
    def write(name, value): (run/name).write_text(json.dumps(value, indent=2)+'\n', encoding='utf-8')
    def actors(): return list(U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors())
    def load(package):
        N.clean(U)
        if N.world(U).get_outermost().get_path_name() != package:
            A.require(U.EditorLoadingAndSavingUtils.load_map(package), 'Map load failed: '+package)
        A.require(N.world(U).get_outermost().get_path_name() == package, 'Wrong loaded world')
    def one(cls):
        values = [a for a in actors() if isinstance(a, cls)]
        A.require(len(values)==1, 'Exactly one '+str(cls)+' required'); return values[0]
    def verify_marker(target, yaw):
        matches = [a for a in actors() if TAG in [str(t) for t in a.get_editor_property('tags')]]
        A.require(len(matches)==1 and isinstance(matches[0],U.TargetPoint), 'One native shore target required')
        marker = matches[0]
        A.require(not marker.get_editor_property('is_editor_only_actor'), 'Marker would be stripped from game')
        A.require(max(abs(a-b) for a,b in zip(P.xyz(marker.get_actor_location()),P.xyz(target)))<.001,
                  'Shore marker location differs')
        A.require(abs(marker.get_actor_rotation().yaw-yaw)<.001, 'Shore marker yaw differs')
        return {'path':marker.get_path_name(),'transform':N.A.transform(marker.get_actor_transform()),
                'is_editor_only_actor':False,'tags':[str(t) for t in marker.get_editor_property('tags')]}
    def add_marker(target, yaw):
        A.require(not any(TAG in [str(t) for t in a.get_editor_property('tags')] for a in actors()), 'Marker already exists')
        marker = U.get_editor_subsystem(U.EditorActorSubsystem).spawn_actor_from_class(
            U.TargetPoint,target,U.Rotator(pitch=0,yaw=yaw,roll=0))
        A.require(marker is not None, 'TargetPoint spawn failed')
        marker.set_actor_label('Recovery_Shore')
        marker.set_editor_property('tags',[U.Name(TAG)])
        marker.set_editor_property('is_editor_only_actor',False)
        return verify_marker(target,yaw)
    try:
        N.clean(U)
        A.require(Path(U.Paths.convert_relative_path_to_full(U.Paths.project_dir())).resolve()
                  ==(ROOT/'unreal/SeaplaneVR').resolve(), 'Wrong project')
        protected = A.files()
        bound = [Path(__file__),ROOT/'unreal/SeaplaneVR/Content/Python/seaplane_toolset/builders.py',
                 ROOT/'unreal/SeaplaneVR/Binaries/Win64/UnrealEditor-SeaplaneVR.dll',
                 ROOT/'unreal/SeaplaneVR/Binaries/Win64/UnrealEditor-SeaplaneVRTests.dll']
        report['input_sha256'] = {str(p.relative_to(ROOT)):A.sha(p) for p in bound}
        if mode!='AUDIT':
            for package,sha in BASELINES.items(): A.require(A.sha(package_file(package))==sha, 'Baseline changed: '+package)
            A.require(not package_file(DEST).exists() and not U.EditorAssetLibrary.does_asset_exist(DEST), 'New fixture required')
        else:
            accepted = json.loads((ROOT/'gates/mcp'/APPLY_RUN/'result.json').read_text(encoding='utf-8'))
            A.require(accepted['result']=='SAVED_VERIFIED' and accepted['pid']!=os.getpid(), 'Fresh successful author required')
            for package,sha in accepted['map_sha256'].items(): A.require(A.sha(package_file(package))==sha,'Saved map changed')
        load(PRODUCTION)
        start = one(U.PlayerStart); plane = one(U.SeaplaneJourneyAircraft); gangway = one(U.SeaplaneGangway)
        A.require(plane.get_editor_property('gangway')==gangway and gangway.get_editor_property('aircraft')==plane,
                  'Preserve actual bidirectional gangway binding')
        defaults = U.get_default_object(U.VRExplorerCharacter)
        capsule = defaults.get_editor_property('capsule_component')
        radius,height = capsule.get_unscaled_capsule_radius(),capsule.get_unscaled_capsule_half_height()
        A.require((radius,height)==(30,88), 'Canonical standing capsule changed')
        trace_start = start.get_actor_location()+U.Vector(0,0,100)
        floor = P.hit_record(U,U.SystemLibrary.capsule_trace_single_by_profile(N.world(U),trace_start,
            trace_start-U.Vector(0,0,300),radius,height,U.Name('Pawn'),False,[start],U.DrawDebugTrace.NONE,False))
        A.require(floor['blocking_hit'] and not floor['initial_overlap'] and floor['impact_normal'][2]
                  >=defaults.get_editor_property('character_movement').get_walkable_floor_z(), 'Shore floor unsupported')
        target = U.Vector(*floor['location_cm'])+U.Vector(0,0,2)
        yaw = start.get_actor_rotation().yaw
        overlap = U.SystemLibrary.capsule_overlap_components(N.world(U),target,radius,height,
            [U.ObjectTypeQuery.ECC_WORLD_STATIC,U.ObjectTypeQuery.ECC_WORLD_DYNAMIC,
             U.ObjectTypeQuery.ECC_PHYSICS_BODY,U.ObjectTypeQuery.ECC_PAWN],U.PrimitiveComponent,[start])
        blockers = [c.get_path_name() for c in overlap or []
                    if c.get_collision_response_to_channel(U.CollisionChannel.ECC_PAWN)==U.CollisionResponseType.ECR_BLOCK]
        A.require(not blockers,'Shore capsule obstructed')
        report.update(target_cm=P.xyz(target),yaw_deg=yaw,floor=floor,pawn_blockers=blockers,
                      source_sha256=BASELINES[SOURCE],capsule_cm={'radius':radius,'half_height':height})
        before = O.observe(U,N); write('production-before.json',before)
        if mode=='APPLY':
            A.require(run_id==APPLY_RUN,'Pinned apply run required')
            report['mutation_started']=True
            report['production_marker']=add_marker(target,yaw)
            A.require(U.EditorLoadingAndSavingUtils.save_map(N.world(U),PRODUCTION),'Production save failed')
        elif mode=='AUDIT': report['production_marker']=verify_marker(target,yaw)
        after=O.observe(U,N); write('production-after.json',after)
        N.C.equal(without_marker(after),without_marker(before),'Production outside one marker')
        if mode=='AUDIT':
            previous=json.loads((ROOT/'gates/mcp'/APPLY_RUN/'production-after.json').read_text(encoding='utf-8'))
            N.C.equal(after,previous,'Fresh complete production world')
        load(SOURCE)
        source=O.observe(U,N); write('fixture-source.json',source)
        if mode=='APPLY':
            A.require(U.EditorLoadingAndSavingUtils.save_map(N.world(U),DEST),'Fixture Save As failed')
            # Save As does not select the new map on this host. Load it explicitly.
            load(DEST)
            N.C.equal(without_marker(O.observe(U,N),True),source,'Full copied world')
            report['fixture_marker']=add_marker(target,yaw)
            A.require(U.EditorLoadingAndSavingUtils.save_map(N.world(U),DEST),'Fixture marker save failed')
        elif mode=='AUDIT':
            load(DEST); report['fixture_marker']=verify_marker(target,yaw)
        if mode!='PREFLIGHT':
            fixture=O.observe(U,N); write('fixture-after.json',fixture)
            N.C.equal(without_marker(fixture,True),source,'Fixture outside one marker')
            if mode=='AUDIT':
                previous=json.loads((ROOT/'gates/mcp'/APPLY_RUN/'fixture-after.json').read_text(encoding='utf-8'))
                N.C.equal(fixture,previous,'Fresh complete recovery fixture')
        load(PRODUCTION)
        allowed={str(package_file(p).relative_to(CONTENT)) for p in (PRODUCTION,DEST)} if mode=='APPLY' else set()
        current=A.files()
        A.require({k:v for k,v in protected.items() if k not in allowed}
                  =={k:v for k,v in current.items() if k not in allowed},'Other Content changed')
        A.require(A.sha(package_file(SOURCE))==BASELINES[SOURCE],'Parked gangway fixture changed')
        A.require(all(A.sha(ROOT/p)==h for p,h in report['input_sha256'].items()),'Authoring inputs changed')
        N.clean(U)
        report.update(result='SAVED_VERIFIED' if mode=='APPLY' else 'VERIFIED',protected_unchanged=True,
            map_sha256={p:A.sha(package_file(p)) for p in (PRODUCTION,SOURCE,DEST) if package_file(p).exists()},
            limits=['Editor geometry only; runtime must revalidate floor/capsule/head and water',
                    'Fixture starts near aircraft; it cannot accept production shore traversal or full journey'])
    except Exception as error:
        report.update(error=str(error),traceback=traceback.format_exc())
    write('result.json',report)
    A.require(report['result']!='FAIL',report.get('error','Recovery scene failed')+'; '+str(run/'result.json'))
    return json.dumps(report)
