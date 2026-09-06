"""Read-only MCP binding audit for the current physical throttle and presentation rail."""
from pathlib import Path
import hashlib
import importlib.util
import json
import math
import os
import re
import traceback
import unreal as U

ROOT = Path(__file__).resolve().parents[2]
BASE = 'docs/audits/2026-09-06-gangway-unmoor/raw/gates/mcp/p3-unmoor-fixture-audit-2'
WORLD = '/Game/SeaplaneVR/Maps/L_IslandJourney_V1'

def module(name):
    spec = importlib.util.spec_from_file_location('_grip_binding_' + name, ROOT/'scripts/game'/f'{name}.py')
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value

def sha(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()

def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))

def require(value, reason):
    if not value:
        raise RuntimeError(reason)

def main(run_id):
    require(re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,69}', run_id or ''), 'Fresh safe run ID required')
    run = ROOT/'gates/mcp'/run_id
    run.mkdir(parents=True, exist_ok=False)
    result = {'schema':'cockpit-grip-binding-v1', 'mode':'AUDIT', 'result':'FAIL', 'pid':os.getpid(),
              'physical_grab_or_device_acceptance':False, 'mutation_started':False, 'run_id':run_id}
    try:
        N, O, P, F = (module(name) for name in ('make_navigation_scene','assign_production_cockpit',
                                               'probe_journey_spawn','make_journey_client_fixture'))
        require(Path(U.Paths.project_dir()).resolve() == (ROOT/'unreal/SeaplaneVR').resolve(), 'Wrong project')
        N.clean(U)
        require(N.world(U).get_outermost().get_path_name() == WORLD, 'Inspect clean production map first')
        content = ROOT/'unreal/SeaplaneVR/Content'
        def content_hashes():
            return {p.relative_to(content).as_posix():sha(p) for p in content.rglob('*')
                    if p.is_file() and p.suffix in ('.uasset','.umap','.uexp','.ubulk')}
        before = content_hashes()
        baseline = read(ROOT/'docs/audits/2026-09-06-canopy-normals/native/p3-canopy-normals-scene-audit-1/result.json')['content_after']
        require(before == baseline, 'Saved content differs from current verified checkpoint')
        observed = O.observe(U,N)
        N.C.equal(observed, read(ROOT/BASE/'L_IslandJourney_V1-world.json'), 'Complete current production world')
        actors = [a for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors()
                  if isinstance(a,U.SeaplaneJourneyAircraft)]
        require(len(actors) == 1, 'One independent Journey aircraft required')
        plane = actors[0]
        parts = [c for c in plane.get_components_by_class(U.StaticMeshComponent)
                 if 'seaplane-part:Throttle' in [str(t) for t in c.get_editor_property('component_tags')]]
        presenters = list(plane.get_components_by_class(U.SeaplaneAircraftPresentationComponent))
        require(len(parts) == len(presenters) == 1, 'One canonical throttle mesh and presenter required')
        part, presenter = parts[0], presenters[0]
        body = plane.get_editor_property('physics_body')
        require(part.get_attach_parent() == body and part.get_owner() == plane, 'Throttle must attach directly to its physics owner')
        require(part.get_collision_enabled() == U.CollisionEnabled.NO_COLLISION and not part.is_simulating_physics()
                and not part.get_editor_property('body_instance').get_editor_property('auto_weld'), 'Visual throttle must remain nonphysical')
        idle = plane.get_editor_property('throttle_grip_in_physics')
        runtime = read(ROOT/'artifacts/aircraft/s21-runtime-boarding-source-v1/runtime-profile.json')
        expected = {'location_cm':runtime['anchors']['throttle_grip_in_physics']['translation_cm'], 'rotation_deg':[0,0,0]}
        F.require_pose(idle,expected,'Reviewed idle throttle anchor')
        F.require_pose(part.get_relative_transform(),expected,'Actual saved throttle at reviewed grip')
        game_mode = U.get_default_object(U.SeaplaneJourneyGameMode)
        pawn_class = game_mode.get_editor_property('default_pawn_class')
        require(pawn_class.get_path_name() == '/Script/SeaplaneVR.VRExplorerCharacter', 'Unexpected production explorer class')
        explorer = U.get_default_object(pawn_class)
        travel = float(explorer.get_editor_property('throttle_travel_cm'))
        rendered_travel = float(presenter.get_editor_property('throttle_travel_cm'))
        reach = float(explorer.get_editor_property('grab_reach_cm'))
        require(all(math.isfinite(v) for v in (travel, rendered_travel, reach))
                and travel == rendered_travel == 18 and reach == 12, 'Reviewed control travel/reach differs')
        rows = []
        # Predictions from the actual saved rail are labelled as bindings. This
        # audit neither moves a control nor substitutes for a tracked-hand test.
        for setting in (0,.25,.5,.75,1):
            target = idle.transform_location(U.Vector(setting*travel,0,0))
            rows.append({'value':setting, 'grip_in_physics_cm':P.xyz(target), 'idle_offset_cm':setting*travel,
                         'old_idle_radius_contains_grip':setting*travel <= reach})
        bound = ['scripts/game/audit_cockpit_grip_binding.py','scripts/game/assign_production_cockpit.py',
                 'scripts/game/make_navigation_scene.py','scripts/game/probe_journey_spawn.py','scripts/game/make_journey_client_fixture.py',
                 'artifacts/aircraft/s21-runtime-boarding-source-v1/runtime-profile.json', BASE+'/L_IslandJourney_V1-world.json',
                 'unreal/SeaplaneVR/Content/Python/seaplane_toolset/builders.py',
                 'unreal/SeaplaneVR/Source/SeaplaneVR/Public/Journey/SeaplaneCockpitControlMath.h',
                 'unreal/SeaplaneVR/Source/SeaplaneVR/Private/Journey/VRExplorerCharacter.cpp',
                 'unreal/SeaplaneVR/Source/SeaplaneVR/Private/Journey/SeaplaneAircraftPresentationComponent.cpp',
                 'unreal/SeaplaneVR/Binaries/Win64/UnrealEditor-SeaplaneVR.dll',
                 'unreal/SeaplaneVR/Binaries/Win64/UnrealEditor-SeaplaneVRTests.dll']
        result.update(input_sha256={p:sha(ROOT/p) for p in bound}, plane=plane.get_path_name(), throttle=part.get_path_name(),
                      mesh=part.get_editor_property('static_mesh').get_path_name(), parent=body.get_path_name(),
                      idle_pose=N.A.transform(idle), part_pose=N.A.transform(part.get_relative_transform()),
                      explorer_class=pawn_class.get_path_name(), travel_cm=travel, presentation_travel_cm=rendered_travel,
                      grab_reach_cm=reach, derived_rail_bindings=rows,
                      grip_acquire_threshold=float(explorer.get_editor_property('grip_acquire_threshold')),
                      grip_release_threshold=float(explorer.get_editor_property('grip_release_threshold')))
        N.clean(U)
        N.C.equal(O.observe(U,N), observed, 'No live world change during grip audit')
        require(content_hashes() == before, 'Saved content changed during grip audit')
        result.update(result='VERIFIED_BINDING_ONLY', content_packages=len(before), protected_unchanged=True,
                      production_sha256=before[WORLD[6:]+'.umap'])
    except Exception as error:
        result.update(error=str(error),traceback=traceback.format_exc())
    (run/'result.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8',newline='')
    require(result['result'] == 'VERIFIED_BINDING_ONLY', result.get('error','Audit failed')+'; '+str(run/'result.json'))
    return json.dumps({'result':result['result'],'receipt':str(run/'result.json')})
