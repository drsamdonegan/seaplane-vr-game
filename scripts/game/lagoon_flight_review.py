"""Finite desktop input actions for reviewing the real seated aircraft in PIE."""
from pathlib import Path
import json,re,time,traceback,math
import unreal as U

def main(mode,run_id):
    if not re.fullmatch(r'[a-z0-9-]{1,80}',run_id):raise RuntimeError('Bounded review receipt name')
    options={'RAMP':('USE_LEFT',.15,1.),'MOOR':('MOOR_TOGGLE',.15,1.),'ENGINE':('QUICK_START',.15,1.),'THROTTLE_UP':('THROTTLE',.30,1.),'THROTTLE_DOWN':('THROTTLE',.30,-1.),'YAW_POS':('FLIGHT_YAW',2.,.5),'YAW_NEG':('FLIGHT_YAW',2.,-.5),'PITCH_UP':('FLIGHT_PITCH_ROLL',2.,.2),'PITCH_DOWN':('FLIGHT_PITCH_ROLL',2.,-.2)}
    if mode not in [*options,'READ','CLEARANCE','TICK_BEGIN','TICK_END','TAXI']:raise RuntimeError('Declared finite flight review action')
    world=U.get_editor_subsystem(U.UnrealEditorSubsystem).get_game_world()
    if not world:raise RuntimeError('Existing PIE required')
    players=U.GameplayStatics.get_all_actors_of_class(world,U.VRExplorerCharacter)
    planes=U.GameplayStatics.get_all_actors_of_class(world,U.SeaplaneJourneyAircraft)
    if len(players)!=1 or len(planes)!=1:raise RuntimeError('One player and aircraft')
    pawn,plane=players[0],planes[0]
    if not pawn.is_flat_development_mode():raise RuntimeError('Real desktop player required')
    out=Path('D:/SeaplaneVR-Authoring/environment-gates/native')/run_id;out.mkdir(exist_ok=False)
    if mode in ['TICK_BEGIN','TICK_END']:
        perf=U.get_default_object(U.load_class(None,'/Script/UnrealEd.EditorPerformanceSettings'));key='bThrottleCPUWhenNotForeground';before=perf.get_editor_property(key)
        if mode=='TICK_BEGIN':
            if hasattr(U,'_lagoon_review_tick_original'):raise RuntimeError('Existing editor tick review')
            U._lagoon_review_tick_original=before;perf.set_editor_property(key,False)
        else:
            if not hasattr(U,'_lagoon_review_tick_original'):raise RuntimeError('Known editor tick review required')
            perf.set_editor_property(key,U._lagoon_review_tick_original);del U._lagoon_review_tick_original
        r=dict(result=mode+'_PASS',before=before,after=perf.get_editor_property(key),scope='Transient editor background scheduling only; no game focus, input guards, time scale, physics or saved configuration changes.')
        (out/'result.json').write_text(json.dumps(r,indent=2),encoding='utf-8');return json.dumps(r)
    if pawn.get_journey_state()!=U.ExplorerState.SEATED:raise RuntimeError('Real seated desktop player required')
    def observe():
        t=plane.get_editor_property('flight_model').get_telemetry();v=plane.get_actor_location();body=plane.get_editor_property('physics_body');velocity=body.get_physics_linear_velocity();angular=body.get_physics_angular_velocity_in_degrees();router=plane.get_editor_property('input_router')
        return dict(state=str(pawn.get_journey_state()),position_cm=[v.x,v.y,v.z],velocity_cm_s=[velocity.x,velocity.y,velocity.z],angular_velocity_deg_s=[angular.x,angular.y,angular.z],controls={n:getattr(router,'get_'+n)() for n in ['throttle','pitch','roll','yaw']},gangway=str(plane.get_editor_property('gangway').get_gangway_state()),gangway_message=plane.get_editor_property('gangway').get_gangway_message(),telemetry={n:t.get_editor_property(n) for n in ['airspeed_mps','altitude_m','heading_deg','pitch_deg','roll_deg','engine_mode','engine_rpm','thrust_n','completed_simulation_time_seconds','saw_non_finite','controls_ready']})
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
    sub=subsystems[0]
    if mode=='TAXI':return taxi_review(U,world,pawn,sub,r,observe,write,out)
    name,duration,value=options[mode]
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
            amount=value if elapsed<duration else 0
            sub.inject_input_vector_for_action(action,U.Vector(0,amount,0) if name=='FLIGHT_PITCH_ROLL' else U.Vector(amount,0,0),[],[])
            if elapsed-state['last']>.2:r['samples'].append(dict(seconds=elapsed,**observe()));state['last']=elapsed;write()
        except Exception:finish(traceback.format_exc())
    state['handle']=U.register_slate_post_tick_callback(tick);write()
    return json.dumps(dict(result='RUNNING',receipt=str(out/'result.json')))


def taxi_review(U,world,pawn,sub,r,observe,write,out):
    """A finite review pilot using ordinary inputs, with telemetry feedback each tick."""
    initial=observe();p=initial['position_cm'];t=initial['telemetry']
    if math.dist(p[:2],[4306.625152587891,-15569.999694824219])>60:
        raise RuntimeError('Begin at the inspected berth; no repositioning')
    if 'STOWED' not in initial['gangway'] or not t['controls_ready'] or t['engine_mode']!=0 or initial['controls']['throttle']!=0:
        raise RuntimeError('Stowed ramp, fresh controls, engine off and zero throttle required; release mooring normally first')
    actions=pawn.get_editor_property('input_config').get_editor_property('actions')
    selected={n:actions[getattr(U.JourneyAction,n)] for n in ['FLIGHT_YAW','THROTTLE','QUICK_START']}
    state=dict(start=U.GameplayStatics.get_time_seconds(world),wall=time.perf_counter(),handle=None,last=-1,waypoint=0,stopping=None,error=None)
    route=[[0.,-14000.],[0.,-10000.]]
    r.update(result='RUNNING',route_xy_cm=route,samples=[],scope='Finite mono PIE taxi review through ordinary Enhanced Input. Feedback steering; no pose, force, physics, focus, ownership or saved asset changes.')
    U._lagoon_flight_review_active=True
    def inject(name,value):sub.inject_input_vector_for_action(selected[name],U.Vector(value,0,0),[],[])
    def finish(error=None):
        for n in selected:inject(n,0)
        U.unregister_slate_post_tick_callback(state['handle']);U._lagoon_flight_review_active=False
        r.update(result='TAXI_REVIEW_FAIL' if error else 'TAXI_WAYPOINTS_COMPLETE',error=error,after=observe());write()
    def tick(dt):
        try:
            now=observe();elapsed=U.GameplayStatics.get_time_seconds(world)-state['start'];tel=now['telemetry'];x,y,z=now['position_cm']
            if pawn.get_journey_state()!=U.ExplorerState.SEATED:finish('Left seated state; ordinary focus-loss shutdown applies');return
            error=None
            if elapsed>65 or time.perf_counter()-state['wall']>80:error='Finite route deadline'
            if tel['saw_non_finite'] or abs(tel['pitch_deg'])>12 or abs(tel['roll_deg'])>12:error='Flight attitude/finite guard'
            if not (-2000<x<5000 and -16500<y<-8000):error='Left bounded taxi review area'
            if error and state['stopping'] is None:state.update(stopping=elapsed,error=error)
            if state['stopping'] is None and math.dist([x,y],route[state['waypoint']])<350:
                state['waypoint']+=1
                if state['waypoint']==len(route):state['stopping']=elapsed
            if state['stopping'] is not None:
                since=elapsed-state['stopping'];inject('FLIGHT_YAW',0);inject('THROTTLE',-1 if now['controls']['throttle']>0 else 0)
                inject('QUICK_START',1 if since<.15 and tel['engine_mode']!=0 else 0)
                if since>8:
                    finish(state['error'] or ('Engine did not stop' if tel['engine_mode']!=0 else None));return
            else:
                dx,dy=route[state['waypoint']][0]-x,route[state['waypoint']][1]-y
                desired=math.degrees(math.atan2(dy,dx));error_heading=(desired-tel['heading_deg']+180)%360-180
                yaw=max(-1,min(1,error_heading/30-now['angular_velocity_deg_s'][2]*.06))
                # Idle power while turning, then only a small amount of throttle below taxi speed.
                target=0.04 if abs(error_heading)<20 and tel['airspeed_mps']<1.5 else 0.
                throttle=now['controls']['throttle'];rate=max(-1,min(1,(target-throttle)*12))
                inject('FLIGHT_YAW',yaw);inject('THROTTLE',rate);inject('QUICK_START',1 if elapsed<.15 else 0)
            if elapsed-state['last']>.25:
                r['samples'].append(dict(seconds=elapsed,waypoint=state['waypoint'],**now));state['last']=elapsed;write()
        except Exception:finish(traceback.format_exc())
    state['handle']=U.register_slate_post_tick_callback(tick);write()
    return json.dumps(dict(result='RUNNING',receipt=str(out/'result.json')))
