"""Finite desktop input actions for reviewing the real seated aircraft in PIE."""
from pathlib import Path
import json,re,time,traceback
import unreal as U

def main(mode,run_id):
    if not re.fullmatch(r'[a-z0-9-]{1,80}',run_id):raise RuntimeError('Bounded review receipt name')
    options={'RAMP':('USE_LEFT',.15,1.),'MOOR':('MOOR_TOGGLE',.15,1.),'ENGINE':('QUICK_START',.15,1.),'THROTTLE_UP':('THROTTLE',.30,1.),'THROTTLE_DOWN':('THROTTLE',.30,-1.)}
    if mode not in [*options,'READ','CLEARANCE']:raise RuntimeError('Declared finite flight review action')
    world=U.get_editor_subsystem(U.UnrealEditorSubsystem).get_game_world()
    if not world:raise RuntimeError('Existing PIE required')
    players=U.GameplayStatics.get_all_actors_of_class(world,U.VRExplorerCharacter)
    planes=U.GameplayStatics.get_all_actors_of_class(world,U.SeaplaneJourneyAircraft)
    if len(players)!=1 or len(planes)!=1:raise RuntimeError('One player and aircraft')
    pawn,plane=players[0],planes[0]
    if not pawn.is_flat_development_mode() or pawn.get_journey_state()!=U.ExplorerState.SEATED:raise RuntimeError('Real seated desktop player required')
    out=Path('D:/SeaplaneVR-Authoring/environment-gates/native')/run_id;out.mkdir(exist_ok=False)
    def observe():
        t=plane.get_editor_property('flight_model').get_telemetry();v=plane.get_actor_location()
        return dict(state=str(pawn.get_journey_state()),position_cm=[v.x,v.y,v.z],gangway=str(plane.get_editor_property('gangway').get_gangway_state()),gangway_message=plane.get_editor_property('gangway').get_gangway_message(),telemetry={n:t.get_editor_property(n) for n in ['airspeed_mps','altitude_m','heading_deg','pitch_deg','roll_deg','engine_mode','engine_rpm','thrust_n','completed_simulation_time_seconds','saw_non_finite','controls_ready']})
    r=dict(result='READ',mode=mode,before=observe(),scope='Finite Enhanced Input action injection through the existing seated producer; no aircraft pose, physics, ownership, focus, controls or asset override. Mono PIE only.')
    def write():(out/'result.json').write_text(json.dumps(r,indent=2),encoding='utf-8')
    if mode=='CLEARANCE':
        def vec(v):return [v.x,v.y,v.z]
        def pose(t):return dict(location_cm=vec(t.translation),quaternion_xyzw=[t.rotation.x,t.rotation.y,t.rotation.z,t.rotation.w],scale=vec(t.scale3d))
        gangway=plane.get_editor_property('gangway');r['hinge']=pose(gangway.get_actor_transform());r['parts']={}
        comps={n:gangway.get_editor_property(n) for n in ['crossarm_render','boarding_step_render']}
        comps['aircraft_traversal']=plane.get_editor_property('traversal_collision')
        for name,c in comps.items():
            mesh=c.static_mesh;b=mesh.get_bounding_box();sections=[]
            for i in range(mesh.get_num_sections(0)):
                data=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,0,i)
                sections.append(dict(vertices_cm=[vec(v) for v in data[0]],indices=list(data[1])))
            body=mesh.get_editor_property('body_setup');aggregate=body.get_editor_property('agg_geom')
            simple={kind:[str(e.export_text()) for e in aggregate.get_editor_property(kind)] for kind in ['box_elems','sphere_elems','sphyl_elems','convex_elems']}
            r['parts'][name]=dict(component=c.get_path_name(),asset=mesh.get_path_name(),world=pose(c.get_world_transform()),local_bounds_cm=[vec(b.min),vec(b.max)],sections=sections,collision_trace_flag=str(body.get_editor_property('collision_trace_flag')),simple_collision=simple)
        write();return json.dumps(dict(result='CLEARANCE_GEOMETRY_READ',receipt=str(out/'result.json')))
    if mode=='READ':write();return json.dumps(r)
    if getattr(U,'_lagoon_flight_review_active',False):raise RuntimeError('Existing finite review action')
    subsystems=[o for o in U.ObjectIterator(U.EnhancedInputLocalPlayerSubsystem) if not o.get_name().startswith('Default__')]
    if len(subsystems)!=1:raise RuntimeError('Exactly one inspected local input subsystem')
    sub=subsystems[0];name,duration,value=options[mode]
    action=pawn.get_editor_property('input_config').get_editor_property('actions')[getattr(U.JourneyAction,name)]
    r.update(result='RUNNING',action=action.get_path_name(),subsystem=sub.get_path_name(),input_duration_game_seconds=duration,samples=[])
    state=dict(start=U.GameplayStatics.get_time_seconds(world),wall=time.perf_counter(),handle=None,last=-1)
    U._lagoon_flight_review_active=True
    def finish(error=None):
        sub.inject_input_vector_for_action(action,U.Vector(),[],[])
        U.unregister_slate_post_tick_callback(state['handle']);U._lagoon_flight_review_active=False
        r.update(result='FAIL' if error else 'FINITE_INPUT_REVIEW_COMPLETE',error=error,after=observe());write()
    def tick(dt):
        try:
            elapsed=U.GameplayStatics.get_time_seconds(world)-state['start']
            if time.perf_counter()-state['wall']>20:finish('Finite input wall deadline');return
            if pawn.get_journey_state()!=U.ExplorerState.SEATED:finish('Left seated state');return
            if elapsed>duration+2:finish();return
            sub.inject_input_vector_for_action(action,U.Vector(value if elapsed<duration else 0,0,0),[],[])
            if elapsed-state['last']>.2:r['samples'].append(dict(seconds=elapsed,**observe()));state['last']=elapsed;write()
        except Exception:finish(traceback.format_exc())
    state['handle']=U.register_slate_post_tick_callback(tick);write()
    return json.dumps(dict(result='RUNNING',receipt=str(out/'result.json')))
