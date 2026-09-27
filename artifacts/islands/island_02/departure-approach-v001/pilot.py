"""Execute a declared, preflighted staging manoeuvre through normal player actions."""
from pathlib import Path
import json,math,os,time,traceback

def run(N,H,run_id,kind='staging'):
    U=N.U;world=U.get_editor_subsystem(U.UnrealEditorSubsystem).get_game_world()
    assert world and 'UEDPIE_0_L_IslandJourney_V1' in world.get_path_name()
    assert not any(getattr(U,k,False) for k in ('_island02_pilot_active','_lagoon_flight_review_active','_cosy_walk_active'))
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
    plan_path=H/('staging-plan.json' if kind=='staging' else 'curve-plan.json')
    plan=json.loads(plan_path.read_text());policy=plan['chosen']
    survey=json.loads((H/('aaa196-staging-1.json' if kind=='staging' else plan['preflight_run_id']+'.json')).read_text());assert survey['pid']==os.getpid() and survey['candidates'][0]['blocked_queries']==0
    if kind!='staging':assert survey['plan_sha256']==N.sha(plan_path)
    first=observe();t=first['telemetry']
    assert math.dist(first['local_m'],plan['start_local_m'])<.5,'Actual initial position outside preflight allowance'
    expected_heading=placement['yaw_deg']+90+plan['heading_offset_deg']
    assert abs((t['heading_deg']-expected_heading+180)%360-180)<.5,'Actual heading outside preflight allowance'
    assert t['airspeed_mps']<.1 and t['engine_mode'] in (0,4) and t['engine_rpm']<5
    assert 'STOWED' in str(plane.get_editor_property('gangway').get_gangway_state())
    assert first['controls']['throttle']<.001 and t['controls_ready']
    systems=[v for v in U.ObjectIterator(U.EnhancedInputLocalPlayerSubsystem) if not v.get_name().startswith('Default__')];assert len(systems)==1
    sub=systems[0];actions=pawn.get_editor_property('input_config').get_editor_property('actions')
    selected={n:actions[getattr(U.JourneyAction,n)] for n in ('FLIGHT_YAW','THROTTLE','QUICK_START')}
    out=H/run_id;out.mkdir(exist_ok=False);(out/'executed-pilot.py').write_bytes(Path(__file__).read_bytes())
    (out/'executed-plan.json').write_bytes(plan_path.read_bytes())
    J=N.module('new_island_jetty_native');geometry=J.berth_sampler(world,J.config())
    r=dict(result='RUNNING',pid=os.getpid(),kind=kind,before=first,policy=policy,samples=[],clearance=[],events=[],scope='Actual ordinary-input travel with sampled clearance. No transforms, forces, physics, focus or camera edits. Near-berth ten-second geometry is a separate check. No package/headset claim.')
    r['policy']={k:v for k,v in policy.items() if k!='trajectory'}
    state=dict(handle=None,wall=time.perf_counter(),start=t['completed_simulation_time_seconds'],last=-1,last_write=-1,last_geometry=-1,heading=t['heading_deg'],angle=0,changed=False,engine=False,pulse_end=-1,error=None,active=True)
    U._island02_pilot_active=True
    def write():N.write(out/'result.json',r)
    def inject(name,v):sub.inject_input_vector_for_action(selected[name],U.Vector(v,0,0),[],[])
    def finish(error=None):
        if not state['active']:return
        state['active']=False;U._island02_pilot_active=False
        for name in selected:inject(name,0)
        if state['engine'] and pawn.get_journey_state()==U.ExplorerState.SEATED:inject('QUICK_START',1)
        U.unregister_slate_post_tick_callback(state['handle'])
        after=observe();r.update(result=(kind.upper()+'_FAIL' if error else kind.upper()+'_INPUT_EXECUTED'),error=error,after=after,angle_deg=state['angle'],target_position_error_m=math.dist(after['local_m'],plan['target_local_m']),target_heading_error_deg=state['angle']-plan['target_angle_deg']);write()
    def tick(unused):
        try:
            now=observe();tel=now['telemetry'];elapsed=tel['completed_simulation_time_seconds']-state['start'];x,y=now['local_m'];v=tel['airspeed_mps']
            if pawn.get_journey_state()!=U.ExplorerState.SEATED or not tel['controls_ready']:finish('Normal readiness guard stopped pilot');return
            if tel['saw_non_finite'] or not tel['completed_physics_valid']:finish('Invalid completed physics');return
            step=(tel['heading_deg']-state['heading']+180)%360-180;state['angle']+=step;state['heading']=tel['heading_deg']
            if kind=='staging' and state['angle']>=policy['first_angle_deg'] and not state['changed']:
                state['changed']=True;r['events'].append(dict(event='HEADING_HOLD',solver_elapsed_s=elapsed,angle_deg=state['angle'],local_m=now['local_m']))
            if abs(x)>30 or not (145<y<207 if kind=='staging' else 195<y<224) or abs(tel['pitch_deg'])>8 or abs(tel['roll_deg'])>8 or not tel['wet_probes'] or v>6:
                state['error']='Staging envelope crossed'
            if elapsed-state['last_geometry']>=.5:
                g=geometry();r['clearance'].append(dict(solver_elapsed_s=elapsed,all_part_box_queries=g['all_part_box_queries'],blocked_parts=g['blocked_parts']));state['last_geometry']=elapsed
                if g['blocked_parts']:state['error']='Actual conservative component contact'
            desired_engine=elapsed<(policy['cut_time_s'] if kind=='staging' else policy['cut_seconds']) and state['error'] is None
            yaw=1 if kind!='staging' or not state['changed'] else max(-1,min(1,(policy['control_angle_deg']-state['angle'])/25-now['yaw_rate_deg_s']*.25))
            if desired_engine!=state['engine']:
                state.update(engine=desired_engine,pulse_end=elapsed+.25)
                r['events'].append(dict(event='ENGINE_ON' if desired_engine else 'ENGINE_OFF',solver_elapsed_s=elapsed,angle_deg=state['angle'],local_m=now['local_m']))
            inject('QUICK_START',1 if elapsed<state['pulse_end'] else 0)
            inject('THROTTLE',max(-1,min(1,-now['controls']['throttle']*8)))
            inject('FLIGHT_YAW',yaw if v>.15 or desired_engine else 0)
            if elapsed-state['last']>=.1:r['samples'].append(dict(solver_elapsed_s=elapsed,angle_deg=state['angle'],requested_yaw=yaw,**now));state['last']=elapsed
            if elapsed-state['last_write']>=1:write();state['last_write']=elapsed
            if elapsed>=(110 if kind=='staging' else 90) and v<.05 and tel['engine_rpm']<5 and abs(now['yaw_rate_deg_s'])<.2:
                error=state['error']
                if math.dist(now['local_m'],plan['target_local_m'])>(.5 if kind=='staging' else 1) or abs(state['angle']-plan['target_angle_deg'])>2:error=error or 'Planned endpoint tolerance'
                finish(error);return
            if elapsed>140 or time.perf_counter()-state['wall']>240:finish(state['error'] or 'Finite staging deadline');return
        except Exception:finish(traceback.format_exc())
    state['handle']=U.register_slate_post_tick_callback(tick);write()
    return json.dumps(dict(result='STAGING_RUNNING',receipt=str(out/'result.json')))
