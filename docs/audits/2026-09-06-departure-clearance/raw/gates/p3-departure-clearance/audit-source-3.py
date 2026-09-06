"""Read-only native collision survey of the authored runway; no flight acceptance."""
from pathlib import Path
import itertools
import json
import os
import traceback
import unreal as U

import importlib.util
_ROOT = Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location("_departure_shared", _ROOT/"scripts/game/audit_cockpit_grip_binding.py")
_shared = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_shared)
module, read, require, sha, ROOT, WORLD, BASE = (_shared.module, _shared.read, _shared.require, _shared.sha, _shared.ROOT, _shared.WORLD, _shared.BASE)


def main(run_id):
    import re
    require(re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,69}', run_id or ''), 'Fresh safe ID required')
    run = ROOT/'gates/mcp'/run_id
    run.mkdir(parents=True, exist_ok=False)
    result = {'schema':'departure-lane-editor-survey-v1', 'result':'FAIL', 'run_id':run_id,
              'pid':os.getpid(), 'mutation_started':False, 'whole_game_acceptance':False,
              'taxi_turn_or_flight_acceptance':False, 'queries':[]}
    try:
        N, O, P = (module(name) for name in ('make_navigation_scene','assign_production_cockpit','probe_journey_spawn'))
        require(Path(U.Paths.project_dir()).resolve() == (ROOT/'unreal/SeaplaneVR').resolve(), 'Wrong project')
        N.clean(U)
        world = N.world(U)
        require(world.get_outermost().get_path_name() == WORLD, 'Clean production required')
        content = ROOT/'unreal/SeaplaneVR/Content'
        def files():
            return {p.relative_to(content).as_posix():sha(p) for p in content.rglob('*')
                    if p.is_file() and p.suffix in ('.uasset','.umap','.uexp','.ubulk')}
        before = files()
        require(before == read(ROOT/'docs/audits/2026-09-06-canopy-normals/native/p3-canopy-normals-scene-audit-1/result.json')['content_after'], 'Content differs')
        observed = O.observe(U,N)
        N.C.equal(observed, read(ROOT/BASE/'L_IslandJourney_V1-world.json'), 'Current world')
        actors = list(U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors())
        planes = [a for a in actors if isinstance(a,U.SeaplaneJourneyAircraft)]
        require(len(planes) == 1, 'Unique aircraft required')
        plane = planes[0]
        body = plane.get_editor_property('physics_body')
        pose = body.get_world_transform()
        data = plane.get_editor_property('data')
        half = data.get_editor_property('hull_half_extent_m') * 100
        require(max(abs(a-b) for a,b in zip(P.xyz(half),P.xyz(body.get_unscaled_box_extent()))) <= .001, 'Data/body dimensions differ')
        boarding_path = ROOT/'artifacts/aircraft/s21-runtime-boarding-source-v1/runtime-profile.json'
        boarding = read(boarding_path)
        nav_path = Path(boarding['berth']['navigation_profile']['path'])
        require(sha(nav_path) == boarding['berth']['navigation_profile']['sha256'], 'Navigation source differs')
        nav = read(nav_path)
        lane = nav['lane']
        require(lane['width_m'] == 30 and lane['length_m'] == 900 and lane['required_depth_m'] == 6, 'Runway contract differs')
        corners = []
        for part in plane.get_components_by_class(U.StaticMeshComponent):
            if not any(str(t).startswith('seaplane-part:') for t in part.get_editor_property('component_tags')):
                continue
            mesh = part.get_editor_property('static_mesh')
            require(mesh is not None, 'Visual part mesh missing')
            ancestor = part.get_attach_parent()
            visited = set()
            while ancestor is not None and ancestor != body:
                require(ancestor.get_path_name() not in visited, 'Cyclic visual attachment')
                visited.add(ancestor.get_path_name())
                ancestor = ancestor.get_attach_parent()
            require(ancestor == body, 'Visual part must descend from its physics owner')
            bounds = mesh.get_bounding_box()
            corners.extend(P.xyz(pose.inverse_transform_location(part.get_world_transform().transform_location(U.Vector(*v))))
                           for v in itertools.product(*zip(P.xyz(bounds.min),P.xyz(bounds.max))))
        require(corners, 'No aircraft visuals')
        low = [min(v[i] for v in corners) for i in range(3)]
        high = [max(v[i] for v in corners) for i in range(3)]
        visual_half = U.Vector(*[(b-a)/2 for a,b in zip(low,high)])
        visual_center = U.Vector(*[(b+a)/2 for a,b in zip(low,high)])
        heading = U.Rotator(pitch=0,yaw=90,roll=0)
        center_offset = visual_center.rotate(heading)
        z = pose.translation.z
        start = U.Vector(0,-lane['start_source_m'][1]*100,z)
        end = U.Vector(0,-lane['end_source_m'][1]*100,z)
        def sweep(name,a,b,size,rotation):
            hit = U.SystemLibrary.box_trace_single_by_profile(world,a,b,size,rotation,U.Name('PhysicsActor'),False,[plane],U.DrawDebugTrace.NONE,False)
            row = {'name':name, 'start_cm':P.xyz(a),'end_cm':P.xyz(b),'half_size_cm':P.xyz(size),
                   'orientation_deg':[rotation.pitch,rotation.yaw,rotation.roll], 'hit':P.hit_record(U,hit)}
            result['queries'].append(row)
            return row
        # These are geometric envelopes, not simulated motion or a rotating turn.
        sweep('hull_center_900m',start,end,half,heading)
        sweep('visual_bounds_center_900m',start+center_offset,end+center_offset,visual_half,heading)
        edge = lane['width_m']*50-visual_half.y
        require(edge > 0, 'Visual wingspan exceeds authored runway width')
        for sign in (-1,1):
            offset = U.Vector(sign*edge,0,0)+center_offset
            sweep('visual_bounds_lane_edge_'+str(sign),start+offset,end+offset,visual_half,heading)
        # Negative control uses a real saved dock collider, without creating an obstacle.
        controls = [c for a in actors for c in a.get_components_by_class(U.StaticMeshComponent)
                    if c.get_editor_property('static_mesh') and c.get_editor_property('static_mesh').get_name() == 'COLV_SM_NAV_Dock_BeachRamp']
        require(len(controls) == 1, 'Unique saved dock collision control required')
        control = controls[0]
        origin,extent,_ = U.SystemLibrary.get_component_bounds(control)
        negative = sweep('negative_control_saved_dock',origin+U.Vector(0,0,extent.z+100),origin-U.Vector(0,0,extent.z+100),U.Vector(5,5,5),heading)
        require(negative['hit']['blocking_hit'] and negative['hit']['component'] == control.get_path_name(), 'Native collision negative control did not detect saved dock')
        depth = []
        for x in (-1500,0,1500):
            for i in range(37):
                y = start.y+(end.y-start.y)*i/36
                hit = U.SystemLibrary.line_trace_single_by_profile(world,U.Vector(x,y,0),U.Vector(x,y,-2000),U.Name('PhysicsActor'),False,[plane],U.DrawDebugTrace.NONE,False)
                row = P.hit_record(U,hit)
                depth.append({'x_cm':x,'y_cm':y,'hit':row})
        blockers = [q['name'] for q in result['queries'][:-1] if q['hit']['blocking_hit']]
        result['depth_samples'] = depth
        require(all(d['hit']['blocking_hit'] and not d['hit']['initial_overlap'] for d in depth), 'Depth survey must find an actual bed at all111 samples')
        minimum_depth = min(-d['hit']['impact_point_cm'][2]/100 for d in depth)
        bound = [Path(__file__),ROOT/'scripts/game/audit_cockpit_grip_binding.py',ROOT/'scripts/game/probe_journey_spawn.py',
                 ROOT/'scripts/game/make_navigation_scene.py',ROOT/'scripts/game/assign_production_cockpit.py',boarding_path,nav_path,
                 ROOT/'unreal/SeaplaneVR/Content/Python/seaplane_toolset/builders.py',
                 ROOT/'unreal/SeaplaneVR/Binaries/Win64/UnrealEditor-SeaplaneVR.dll']
        result.update(input_sha256={str(p):sha(p) for p in bound}, aircraft=plane.get_path_name(), body_half_cm=P.xyz(half),
                      berth_cm=P.xyz(pose.translation), visual_local_bounds_cm=[low,high], lane=lane,
                      depth_samples=depth, minimum_sampled_depth_m=minimum_depth, lane_sweep_blockers=blockers,
                      runway_geometry_clear=not blockers and minimum_depth>=lane['required_depth_m'])
        N.clean(U)
        N.C.equal(O.observe(U,N),observed,'No world change')
        require(files()==before,'No saved content change')
        result.update(result='VERIFIED_OBSERVATIONS',content_packages=len(before),protected_unchanged=True,
                      production_sha256=before[WORLD[6:]+'.umap'])
    except Exception as error:
        result.update(error=str(error),traceback=traceback.format_exc())
    (run/'result.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8',newline='')
    require(result['result']=='VERIFIED_OBSERVATIONS',result.get('error','Failed')+'; '+str(run/'result.json'))
    return json.dumps({'result':result['result'],'receipt':str(run/'result.json'),
                       'runway_geometry_clear':result['runway_geometry_clear'],'minimum_sampled_depth_m':result['minimum_sampled_depth_m']})
