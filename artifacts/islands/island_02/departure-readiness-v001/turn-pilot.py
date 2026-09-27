"""Measure a real low-power water turn through the player's normal input actions."""
from pathlib import Path
import json,math,os,time,traceback

def run(N,H,run_id):
    U=N.U;world=U.get_editor_subsystem(U.UnrealEditorSubsystem).get_game_world()
    assert world and 'UEDPIE_0_L_IslandJourney_V1' in world.get_path_name()
    assert not getattr(U,'_island02_pilot_active',False) and not getattr(U,'_lagoon_flight_review_active',False)
    pawn=U.GameplayStatics.get_all_actors_of_class(world,U.VRExplorerCharacter)[0]
    plane=U.GameplayStatics.get_all_actors_of_class(world,U.SeaplaneJourneyAircraft)[0]
    assert pawn.is_flat_development_mode() and pawn.get_journey_state()==U.ExplorerState.SEATED
    body=plane.get_editor_property('physics_body');model=plane.get_editor_property('flight_model');router=plane.get_editor_property('input_router')
    placement=json.loads((N.ROOT/'scripts/game/new_island.json').read_text())['world_transform']
    theta=math.radians(placement['yaw_deg']);c,s=math.cos(theta),math.sin(theta)
    def local(p):
        x=(p.x-placement['location_cm'][0])/100;y=(p.y-placement['location_cm'][1])/100
        return [c*x+s*y,-s*x+c*y]
    def observe():
        tel=model.get_telemetry()
        fields=('heading_deg','pitch_deg','roll_deg','airspeed_mps','engine_mode','engine_rpm','wet_probes','controls_ready','completed_physics_valid','saw_non_finite','completed_simulation_time_seconds')
        return dict(position_cm=N.xyz(plane.get_actor_location()),local_m=local(plane.get_actor_location()),velocity_cm_s=N.xyz(body.get_physics_linear_velocity()),yaw_rate_deg_s=body.get_physics_angular_velocity_in_degrees().z,telemetry={k:tel.get_editor_property(k) for k in fields},controls={n:getattr(router,'get_'+n)() for n in ('throttle','pitch','roll','yaw')})
    first=observe();t=first['telemetry'];x,y=first['local_m']
    assert -25<x<5 and 145<y<180,'Begin at an inspected actual deep-lagoon stop'
    assert t['airspeed_mps']<.1 and t['engine_mode'] in (0,4) and t['engine_rpm']<5
    assert 'STOWED' in str(plane.get_editor_property('gangway').get_gangway_state())
    assert first['controls']['throttle']<.001 and t['controls_ready']
    systems=[v for v in U.ObjectIterator(U.EnhancedInputLocalPlayerSubsystem) if not v.get_name().startswith('Default__')]
    assert len(systems)==1
    sub=systems[0];actions=pawn.get_editor_property('input_config').get_editor_property('actions')
    selected={n:actions[getattr(U.JourneyAction,n)] for n in ('FLIGHT_YAW','THROTTLE','QUICK_START')}
    out=H/run_id;out.mkdir(exist_ok=False);(out/'executed-pilot.py').write_bytes(Path(__file__).read_bytes())
    J=N.module('new_island_jetty_native');geometry=J.berth_sampler(world,J.config())
    r=dict(result='RUNNING',pid=os.getpid(),before=first,samples=[],clearance=[],events=[],scope='Actual ordinary-input idle-power water turn in production PIE. No transforms, forces, physics, focus or camera edits. No manual/packaged/headset claim.')
    state=dict(handle=None,wall=time.perf_counter(),start=t['completed_simulation_time_seconds'],last=-1,last_geometry=-1,heading=t['heading_deg'],angle=0,phase='TURN',phase_at=0,engine=False,pulse_end=-1,error=None,active=True)
    U._island02_pilot_active=True
    def write():N.write(out/'result.json',r)
    def inject(name,v):sub.inject_input_vector_for_action(selected[name],U.Vector(v,0,0),[],[])
    def phase(name,elapsed,now):
        state.update(phase=name,phase_at=elapsed)
        r['events'].append(dict(event=name,solver_elapsed_s=elapsed,angle_deg=state['angle'],local_m=now['local_m']))
    def finish(error=None):
        if not state['active']:return
        state['active']=False;U._island02_pilot_active=False
        for name in selected:inject(name,0)
        if state['engine'] and pawn.get_journey_state()==U.ExplorerState.SEATED:inject('QUICK_START',1)
        U.unregister_slate_post_tick_callback(state['handle'])
        r.update(result='TURN_REVIEW_FAIL' if error else 'IDLE_TURN_AND_STOP_PASS',error=error,after=observe(),angle_deg=state['angle']);write()
    def tick(unused):
        try:
            now=observe();tel=now['telemetry'];elapsed=tel['completed_simulation_time_seconds']-state['start'];x,y=now['local_m'];v=tel['airspeed_mps']
            if pawn.get_journey_state()!=U.ExplorerState.SEATED or not tel['controls_ready']:finish('Normal readiness guard stopped pilot');return
            if tel['saw_non_finite'] or not tel['completed_physics_valid']:finish('Invalid completed physics');return
            step=(tel['heading_deg']-state['heading']+180)%360-180;state['angle']+=step;state['heading']=tel['heading_deg']
            if state['phase']!='STOP':
                if time.perf_counter()-state['wall']>110 or elapsed>85:state['error']='Finite turn deadline';phase('STOP',elapsed,now)
                if abs(x)>42 or not 115<y<192 or abs(tel['pitch_deg'])>8 or abs(tel['roll_deg'])>8 or not tel['wet_probes']:
                    state['error']='Deep-lagoon turn envelope';phase('STOP',elapsed,now)
                # Measured first run coasted another71deg after shutting down at
                # 340deg. Brake yaw while propwash still provides rudder authority;
                # cut the engine only after heading/rate are already settled.
                if abs(360-state['angle'])<3 and abs(now['yaw_rate_deg_s'])<.5:phase('STOP',elapsed,now)
            if elapsed-state['last_geometry']>=.5:
                g=geometry();r['clearance'].append(dict(solver_elapsed_s=elapsed,all_part_box_queries=g['all_part_box_queries'],blocked_parts=g['blocked_parts']))
                state['last_geometry']=elapsed
                if g['blocked_parts'] and state['phase']!='STOP':state['error']='Actual conservative component contact';phase('STOP',elapsed,now)
            remaining=360-state['angle']
            yaw=1 if remaining>110 and state['phase']!='STOP' else max(-1,min(1,remaining/25-now['yaw_rate_deg_s']*.25))
            desired_engine=state['phase']!='STOP'
            if desired_engine!=state['engine']:state.update(engine=desired_engine,pulse_end=elapsed+.25)
            inject('QUICK_START',1 if elapsed<state['pulse_end'] else 0)
            inject('THROTTLE',max(-1,min(1,-now['controls']['throttle']*8)))
            inject('FLIGHT_YAW',yaw if v>.15 or desired_engine else 0)
            if elapsed-state['last']>=.1:
                r['samples'].append(dict(solver_elapsed_s=elapsed,phase=state['phase'],angle_deg=state['angle'],requested_yaw=yaw,**now));state['last']=elapsed;write()
            if state['phase']=='STOP':
                age=elapsed-state['phase_at']
                if age>8 and v<.05 and tel['engine_rpm']<5 and abs(now['yaw_rate_deg_s'])<.2:
                    finish(state['error'] or (None if 350<state['angle']<370 else 'Did not settle within10deg of full turn'));return
                if age>100 or time.perf_counter()-state['wall']>220:finish(state['error'] or 'Stop deadline');return
        except Exception:finish(traceback.format_exc())
    state['handle']=U.register_slate_post_tick_callback(tick);write()
    return json.dumps(dict(result='TURN_RUNNING',receipt=str(out/'result.json')))
