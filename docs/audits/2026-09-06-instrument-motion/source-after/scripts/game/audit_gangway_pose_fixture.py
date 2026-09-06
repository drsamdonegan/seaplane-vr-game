"""Read-only MCP audit of the retained gangway fixture against current production."""
from pathlib import Path
import hashlib
import importlib.util
import itertools
import json
import os
import re
import traceback
import unreal as U

ROOT = Path(__file__).resolve().parents[2]
CONTENT = ROOT / 'unreal/SeaplaneVR/Content'
PRODUCTION = '/Game/SeaplaneVR/Maps/L_IslandJourney_V1'
FIXTURE = '/Game/SeaplaneVR/Maps/L_JourneyGangwayFixture'
BASELINE = 'docs/audits/2026-09-06-canopy-normals/native/p3-canopy-normals-scene-audit-1/result.json'
WORLDS = {
    PRODUCTION: 'docs/audits/2026-09-06-canopy-normals/native/p3-canopy-normals-save-1/world.json',
    FIXTURE: 'docs/audits/2026-09-06-gangway-clearance/raw/gates/mcp/p2-clearance-apply-1/world-1-after.json',
}

def sha(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()

def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))

def module(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value

def require(value, reason):
    if not value:
        raise RuntimeError(reason)

def files():
    return {p.relative_to(CONTENT).as_posix(): sha(p) for p in CONTENT.rglob('*')
            if p.is_file() and p.suffix in ('.uasset', '.umap', '.uexp', '.ubulk')}

def main(run_id):
    require(re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,69}', run_id or ''), 'Safe fresh run ID required')
    run = ROOT / 'gates/mcp' / run_id
    run.mkdir(parents=True, exist_ok=False)
    result = {'schema':'journey-gangway-fixture-v1', 'mode':'AUDIT', 'run_id':run_id,
              'result':'FAIL', 'pid':os.getpid(), 'map':FIXTURE,
              'mutation_started':False, 'whole_game_acceptance':False, 'maps':{}}
    try:
        N = module('_gangway_pose_navigation', 'scripts/game/make_navigation_scene.py')
        O = module('_gangway_pose_world', 'scripts/game/assign_production_cockpit.py')
        P = module('_gangway_pose_spawn', 'scripts/game/probe_journey_spawn.py')
        require(Path(U.Paths.project_dir()).resolve() == (ROOT/'unreal/SeaplaneVR').resolve(), 'Wrong project')
        N.clean(U)
        require(N.world(U).get_outermost().get_path_name() == PRODUCTION, 'Inspect clean production first')
        before = files()
        require(before == read(ROOT/BASELINE)['content_after'], 'Current saved Content differs from the last verified production checkpoint')
        bound = [BASELINE, *WORLDS.values(), 'scripts/game/audit_gangway_pose_fixture.py',
                 'scripts/game/make_navigation_scene.py', 'scripts/game/assign_production_cockpit.py',
                 'scripts/game/probe_journey_spawn.py', 'unreal/SeaplaneVR/Content/Python/seaplane_toolset/builders.py',
                 'unreal/SeaplaneVR/Source/SeaplaneVR/Public/Journey/SeaplaneGangwayPose.h',
                 'unreal/SeaplaneVR/Source/SeaplaneVR/Private/Journey/SeaplaneGangway.cpp',
                 'unreal/SeaplaneVR/Binaries/Win64/UnrealEditor-SeaplaneVR.dll',
                 'unreal/SeaplaneVR/Binaries/Win64/UnrealEditor-SeaplaneVRTests.dll']
        result['input_sha256'] = {p:sha(ROOT/p) for p in bound}
        for path, baseline in WORLDS.items():
            if N.world(U).get_outermost().get_path_name() != path:
                require(U.EditorLoadingAndSavingUtils.load_map(path), 'Map load failed')
            N.clean(U)
            observation = O.observe(U,N)
            N.C.equal(observation, read(ROOT/baseline), 'Complete saved world ' + path)
            (run/(path.rsplit('/',1)[-1]+'-world.json')).write_text(json.dumps(observation,indent=2)+'\n', encoding='utf-8')
            actors = list(U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors())
            def one(cls):
                selected = [a for a in actors if isinstance(a,cls)]
                require(len(selected)==1, 'Exactly one '+str(cls)+' required')
                return selected[0]
            plane, gangway, start = one(U.SeaplaneJourneyAircraft), one(U.SeaplaneGangway), one(U.PlayerStart)
            require(plane.get_editor_property('gangway') == gangway and gangway.get_editor_property('aircraft') == plane, 'Bidirectional gangway link differs')
            for property_name, role in [('boarding_step_render','SM_NAV_Dock_BoardingStep_Proposed'),('boarding_step_query','COLQ_SM_NAV_Dock_BoardingStep_Proposed'),('boarding_step_vehicle','COLV_SM_NAV_Dock_BoardingStep_Proposed')]:
                mesh = gangway.get_editor_property(property_name).get_editor_property('static_mesh')
                require(mesh.get_path_name() == '/Game/SeaplaneVR/Island/GangwayClearance_V1/'+role+'.'+role, 'Mixed step revisions')
            result['maps'][path] = {'actor_count':len(actors), 'sha256':before[path[6:]+'.umap']}
            data = plane.get_editor_property('data')
            wash = {key:float(data.get_editor_property(key)) for key in
                    ('prop_diameter_m','rudder_propwash_fraction','cn_delta_r','thrust_max_n')}
            require(abs(wash['prop_diameter_m']-2.4)<1e-5 and abs(wash['rudder_propwash_fraction']-.7)<1e-5,
                    'Fresh compiled propwash defaults not present on the actual aircraft data')
            body_pose = plane.get_editor_property('physics_body').get_world_transform()
            geometry = {}
            for name in ('PropDisc','Rudder'):
                parts = [c for c in plane.get_components_by_class(U.StaticMeshComponent)
                         if 'seaplane-part:'+name in [str(t) for t in c.get_editor_property('component_tags')]]
                require(len(parts)==1, 'Unique authored '+name+' required')
                part = parts[0]
                bounds = part.get_editor_property('static_mesh').get_bounding_box()
                points = [P.xyz(body_pose.inverse_transform_location(part.get_world_transform().transform_location(U.Vector(*v))))
                          for v in itertools.product(*zip(P.xyz(bounds.min),P.xyz(bounds.max)))]
                geometry[name] = {'component':part.get_path_name(), 'parent':part.get_attach_parent().get_path_name(),
                                  'body_min_cm':[min(v[i] for v in points) for i in range(3)],
                                  'body_max_cm':[max(v[i] for v in points) for i in range(3)]}
            disc = geometry['PropDisc']
            require(all(abs((disc['body_max_cm'][i]-disc['body_min_cm'][i])*.01-wash['prop_diameter_m'])<1e-4
                        for i in (1,2)), 'Propwash diameter differs from actual authored disc')
            result['maps'][path]['propwash'] = {'data':data.get_path_name(), 'tuning':wash,
                                              'geometry':geometry, 'coverage_is_calibrated':False}

            if path == FIXTURE:
                physics = plane.get_editor_property('physics_body').get_world_transform()
                target = physics.transform_location(plane.get_editor_property('approach_in_physics').translation)+U.Vector(0,0,2)
                require(max(abs(a-b) for a,b in zip(P.xyz(start.get_actor_location()),P.xyz(target)))<=.001, 'Fixture start differs from approach')
                require([str(t) for t in start.get_editor_property('tags')]==['JourneyClientStart'], 'Fixture start tag differs')
                defaults=U.get_default_object(U.VRExplorerCharacter)
                capsule=defaults.get_editor_property('capsule_component')
                radius,height=capsule.get_unscaled_capsule_radius(),capsule.get_unscaled_capsule_half_height()
                hit=U.SystemLibrary.capsule_trace_single_by_profile(N.world(U),target,target-U.Vector(0,0,15),radius,height,U.Name('Pawn'),False,[start],U.DrawDebugTrace.NONE,False)
                floor=P.hit_record(U,hit)
                overlaps=U.SystemLibrary.capsule_overlap_components(N.world(U),target,radius,height,[U.ObjectTypeQuery.ECC_WORLD_STATIC,U.ObjectTypeQuery.ECC_WORLD_DYNAMIC,U.ObjectTypeQuery.ECC_PHYSICS_BODY,U.ObjectTypeQuery.ECC_PAWN],U.PrimitiveComponent,[start])
                blockers=[c.get_path_name() for c in overlaps or [] if c.get_collision_response_to_channel(U.CollisionChannel.ECC_PAWN)==U.CollisionResponseType.ECR_BLOCK]
                require(floor['blocking_hit'] and not floor['initial_overlap'] and floor['impact_normal'][2]>=defaults.get_editor_property('character_movement').get_walkable_floor_z() and not blockers, 'Fixture start lacks clear supported capsule')
                result.update(target_cm=P.xyz(target),floor=floor,pawn_blockers=blockers)
        require(U.EditorLoadingAndSavingUtils.load_map(PRODUCTION), 'Restore production editor map')
        N.clean(U)
        N.C.equal(O.observe(U,N),read(ROOT/WORLDS[PRODUCTION]),'Restored production world')
        require(files()==before, 'Saved Content changed during read-only audit')
        require(all(sha(ROOT/p)==h for p,h in result['input_sha256'].items()), 'Inputs changed during audit')
        result.update(result='VERIFIED', map_sha256=before[FIXTURE[6:]+'.umap'], production_sha256=before[PRODUCTION[6:]+'.umap'], protected_unchanged=True, content_packages=len(before))
    except Exception as error:
        result.update(error=str(error), traceback=traceback.format_exc())
    (run/'result.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    require(result['result']=='VERIFIED', result.get('error','Audit failed')+'; '+str(run/'result.json'))
    return json.dumps({'result':result['result'], 'receipt':str(run/'result.json')})
