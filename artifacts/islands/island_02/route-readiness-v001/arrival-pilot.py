"""Bounded ordinary-input pilot for route measurements in the actual production PIE.

No transforms, velocities, forces, settings, focus or control ownership are changed.
This is a desktop review pilot, not a claim of manual or headset acceptance.
"""
from pathlib import Path
import hashlib,json,math,os,re,time,traceback
import unreal as U

ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game')
OUT=Path('D:/SeaplaneVR-Authoring/new-island/flight')

def clamp(x,a,b):return max(a,min(b,x))
def delta(a,b):return (b-a+180)%360-180
def xyz(v):return [v.x,v.y,v.z]

def main(mode,run_id):
    if mode not in ('READ','CAPTURE','DEPARTURE','OUTBOUND','TAXI_IN','TAXI_BERTH') or not re.fullmatch(r'[a-z0-9-]{1,70}',run_id):raise ValueError('Bounded review mode required')
    level=U.get_editor_subsystem(U.LevelEditorSubsystem)
    if not level.is_in_play_in_editor():raise RuntimeError('Existing owned production PIE required')
    world=U.get_editor_subsystem(U.UnrealEditorSubsystem).get_game_world()
    if 'UEDPIE_0_L_IslandJourney_V1' not in world.get_path_name():raise RuntimeError('Production PIE only')
    pawns=U.GameplayStatics.get_all_actors_of_class(world,U.VRExplorerCharacter)
    planes=U.GameplayStatics.get_all_actors_of_class(world,U.SeaplaneJourneyAircraft)
    if len(pawns)!=1 or len(planes)!=1:raise RuntimeError('Unique real player/aircraft required')
    pawn,plane=pawns[0],planes[0]
    if not pawn.is_flat_development_mode() or pawn.get_journey_state()!=U.ExplorerState.SEATED:raise RuntimeError('Normally seated desktop player required')
    body=plane.get_editor_property('physics_body');model=plane.get_editor_property('flight_model');router=plane.get_editor_property('input_router')
    def observe():
        tel=model.get_telemetry();t={n:tel.get_editor_property(n) for n in ['airspeed_mps','altitude_m','pitch_deg','roll_deg','heading_deg','alpha_deg','beta_deg','engine_mode','engine_rpm','thrust_n','lift_n','buoyancy_n','planing_lift_n','wetted_area_m2','wet_probes','saw_non_finite','completed_physics_valid','controls_ready','completed_simulation_time_seconds']}
        a=xyz(body.get_physics_angular_velocity_in_degrees());q=body.get_world_transform().rotation;v=[q.x,q.y,q.z]
        def cross(a,b):return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
        c=cross(v,a);d=cross(v,c);rates=[a[i]-2*q.w*c[i]+2*d[i] for i in range(3)]
        roll=math.radians(t['roll_deg']);pitch=math.radians(t['pitch_deg'])
        yaw_rate=(-rates[1]*math.sin(roll)+rates[2]*math.cos(roll))/max(.1,math.cos(pitch))
        euler=[-rates[0]+yaw_rate*math.sin(pitch),-(rates[1]*math.cos(roll)+rates[2]*math.sin(roll)),yaw_rate]
        return dict(position_cm=xyz(plane.get_actor_location()),velocity_cm_s=xyz(body.get_physics_linear_velocity()),angular_velocity_deg_s=a,euler_rates_deg_s=euler,controls={n:getattr(router,'get_'+n)() for n in ('throttle','pitch','roll','yaw')},telemetry=t,state=str(pawn.get_journey_state()),gangway=str(plane.get_editor_property('gangway').get_gangway_state()))
    before=observe();out=OUT/run_id;out.mkdir(parents=True,exist_ok=False)
    (out/'pilot.py').write_bytes(Path(__file__).read_bytes())
    layout=json.loads((ROOT/'scripts/game/new_island.json').read_text());placement=layout['world_transform'];theta=math.radians(placement['yaw_deg'])
    def destination_local(position):
        x=(position[0]-placement['location_cm'][0])/100;y=(position[1]-placement['location_cm'][1])/100
        return [math.cos(theta)*x+math.sin(theta)*y,-math.sin(theta)*x+math.cos(theta)*y]
    r=dict(mode=mode,pid=os.getpid(),result='READ',before=before,script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),samples=[],events=[],scope='Actual production PIE through ordinary Enhanced Input; desktop review pilot. No pose, force, settings, ownership or focus override.')
    def write():(out/'result.json').write_text(json.dumps(r,indent=2),encoding='utf-8')
    if mode=='READ':write();return json.dumps(r)
    if mode=='CAPTURE':
        path=out/'cockpit.png';U.AutomationLibrary.take_high_res_screenshot(1280,720,str(path))
        r.update(result='CAPTURE_REQUESTED',image=str(path));write();return json.dumps(dict(result=r['result'],image=str(path)))
    if getattr(U,'_lagoon_flight_review_active',False) or getattr(U,'_island02_pilot_active',False):raise RuntimeError('Another finite input operation is active')
    initial_local=destination_local(before['position_cm'])
    start_area=abs(initial_local[0])<80 and -1500<initial_local[1]<0 if mode=='TAXI_IN' else -8000<before['position_cm'][0]<5000 and -16000<before['position_cm'][1]<0
    if mode=='TAXI_BERTH':start_area=abs(initial_local[0])<30 and 0<initial_local[1]<180
    if not start_area or before['telemetry']['airspeed_mps']>2 or before['telemetry']['engine_mode'] not in (0,4) or before['telemetry']['engine_rpm']>5 or 'STOWED' not in before['gangway'] or before['controls']['throttle']>.001:raise RuntimeError('Start stopped/engine-off in the inspected taxi basin, ramp stowed')
    systems=[s for s in U.ObjectIterator(U.EnhancedInputLocalPlayerSubsystem) if not s.get_name().startswith('Default__')]
    if len(systems)!=1:raise RuntimeError('One real input subsystem required')
    r['input_sha256']={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [ROOT/'scripts/game/new_island.json',ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap',ROOT/'unreal/SeaplaneVR/Binaries/Win64/UnrealEditor-SeaplaneVR.dll']}
    sub=systems[0];actions=pawn.get_editor_property('input_config').get_editor_property('actions')
    selected={n:actions[getattr(U.JourneyAction,n)] for n in ('FLIGHT_PITCH_ROLL','FLIGHT_YAW','THROTTLE','QUICK_START')}
    data=plane.get_editor_property('data');mass=data.get_editor_property('mass_kg');area=data.get_editor_property('wing_area_m2');rho=data.get_editor_property('air_density');cl0=data.get_editor_property('cl0');cla=data.get_editor_property('cl_alpha_per_rad')
    s=dict(phase='ALIGN',phase_at=0,start=U.GameplayStatics.get_time_seconds(world),last_time=U.GameplayStatics.get_time_seconds(world),wall=time.perf_counter(),last_sample=-1,handle=None,active=True,engine=False,pulse_end=-1,pitch_integral=0,speed_integral=.2,airborne_since=None,contact_since=None,liftoff=None,touchdown=None,error=None)
    if mode in ('TAXI_IN','TAXI_BERTH'):s['phase']='TAXI'
    berth=None
    if mode=='TAXI_BERTH':
        file=ROOT/'artifacts/islands/island_02/route-readiness-v001/berth-config.json';berth=json.loads(file.read_text())
        (out/'taxi-review-config.json').write_bytes(file.read_bytes());r['taxi_config']=berth
    r.update(result='RUNNING',placement=placement,route='Align with home northbound lane, take off, climb to 35 m; '+('join destination entrance centreline, slow and land in external water lane.' if mode=='OUTBOUND' else 'fly open sea ahead for 15 s after climb, land and stop.'),event_detection='Liftoff: wet_probes=0, CG altitude>3 m sustained 1 s. Touchdown: wet_probes>0 and CG<3 m sustained 1 s. Raw completed solver timestamps retained.')
    if mode=='TAXI_IN':r['route']='From actual stopped destination rollout, taxi through the open entrance along its centreline and cut engine at local Y=115 m, coasting to rest short of the future jetty.'
    if mode=='TAXI_BERTH':r['route']='From actual lagoon stop, steer alongside the jetty and cut engine using the measured coast-down prediction; retain ordinary rudder steering while coasting.'
    U._island02_pilot_active=True
    def inject(n,value):sub.inject_input_vector_for_action(selected[n],value if isinstance(value,U.Vector) else U.Vector(value,0,0),[],[])
    def engine(desired,elapsed):
        if desired!=s['engine']:s.update(engine=desired,pulse_end=elapsed+.25)
        inject('QUICK_START',1 if elapsed<s['pulse_end'] else 0)
    def phase(name,elapsed,now):
        s.update(phase=name,phase_at=elapsed)
        r['events'].append(dict(event=name,seconds=elapsed,solver_seconds=now['telemetry']['completed_simulation_time_seconds'],position_cm=now['position_cm']))
    def finish(error=None):
        if not s['active']:return
        s['active']=False;U._island02_pilot_active=False
        for n in selected:inject(n,0)
        if s['engine'] and pawn.get_journey_state()==U.ExplorerState.SEATED:
            # One ordinary input frame shuts down a commanded engine on a failed
            # finite review; subsequent non-injected frames release the action.
            inject('QUICK_START',1);s['engine']=False
        U.unregister_slate_post_tick_callback(s['handle'])
        try:after=observe()
        except Exception:after=None;error=error or 'PIE ended before final observation'
        suffix='_PASS' if mode=='TAXI_IN' else '_STOP_PASS' if mode=='TAXI_BERTH' else '_LANDING_PASS'
        r.update(result=mode+'_REVIEW_FAIL' if error else mode+suffix,error=error,after=after,airborne_seconds=None if s['liftoff'] is None or s['touchdown'] is None else s['touchdown']-s['liftoff']);write()
    def tick(unused):
        try:
            clock=U.GameplayStatics.get_time_seconds(world);dt=clock-s['last_time'];s['last_time']=clock
            if dt<=0:return
            now=observe();t=now['telemetry'];elapsed=clock-s['start'];x,y,z=now['position_cm'];v=t['airspeed_mps'];vz=now['velocity_cm_s'][2]/100
            if pawn.get_journey_state()!=U.ExplorerState.SEATED or not t['controls_ready']:finish('Ordinary focus/readiness guard stopped the pilot');return
            if t['saw_non_finite'] or not t['completed_physics_valid']:finish('Invalid completed physics telemetry');return
            if s['phase']!='STOP' and (time.perf_counter()-s['wall']>420 or elapsed>330):s['error']='Bounded route deadline';phase('STOP',elapsed,now)
            limit_x=500000 if mode in ('OUTBOUND','TAXI_IN','TAXI_BERTH') else 20000
            if s['phase']!='STOP' and (abs(x)>limit_x or y>500000 or z<-50 or abs(t['roll_deg'])>60):s['error']='Route/attitude guard';phase('STOP',elapsed,now)
            wet=t['wet_probes']>0
            if not wet and t['altitude_m']>3:
                if s['airborne_since'] is None:s['airborne_since']=t['completed_simulation_time_seconds']
                if s['liftoff'] is None and t['completed_simulation_time_seconds']-s['airborne_since']>=1:
                    s['liftoff']=s['airborne_since'];r['events'].append(dict(event='LIFTOFF',solver_seconds=s['liftoff']))
            else:s['airborne_since']=None
            if s['liftoff'] is not None and wet and t['altitude_m']<3:
                if s['contact_since'] is None:s['contact_since']=t['completed_simulation_time_seconds']
                if s['touchdown'] is None and t['completed_simulation_time_seconds']-s['contact_since']>=1:
                    s['touchdown']=s['contact_since'];phase('STOP',elapsed,now)
            else:s['contact_since']=None
            target_throttle=0;pitch=0;roll=0;yaw=0;target_pitch=0;target_roll=0
            p=s['phase'];age=elapsed-s['phase_at']
            if p=='TAXI':
                local=destination_local(now['position_cm'])
                heading=placement['yaw_deg']+90+math.degrees(math.atan2(local[0]-(berth['target_body_island_local_m'][0] if berth else 0),berth['lookahead_m'] if berth else 45))
                yaw=clamp(delta(t['heading_deg'],heading)/30-now['angular_velocity_deg_s'][2]*.07,-1,1)
                target_throttle=.015 if v<1.5 else 0
                if abs(local[0])>60 or local[1]>(240 if berth else 190) or abs(t['roll_deg'])>8 or abs(t['pitch_deg'])>10:
                    s['error']='Destination taxi corridor/attitude guard';phase('STOP',elapsed,now)
                elif berth:
                    coast=berth['coast_model'];predicted=math.log1p(coast['quadratic_per_m']*v/coast['linear_per_s'])/coast['quadratic_per_m']+coast['idle_winddown_extra_m']*(t['engine_rpm']/coast['reference_rpm'])**2
                    if local[1]+predicted>=berth['target_body_island_local_m'][1]:
                        r['events'].append(dict(event='PREDICTED_BERTH_ENGINE_CUT',position_local_m=local,predicted_coast_m=predicted,speed_mps=v,rpm=t['engine_rpm']));phase('STOP',elapsed,now)
                elif local[1]>115:phase('STOP',elapsed,now)
            elif p=='ALIGN':
                # A moving look-ahead target avoids an abrupt turn at a close waypoint.
                heading=90-math.degrees(math.atan2(clamp(-x/100,-35,35),50))
                yaw=clamp(delta(t['heading_deg'],heading)/30-now['angular_velocity_deg_s'][2]*.07,-1,1)
                target_throttle=.015 if v<1.5 else 0
                if abs(x)<400 and abs(delta(t['heading_deg'],90))<4 and y>-8000:phase('TAKEOFF',elapsed,now)
                if age>120:s['error']='Could not align in the normal taxi basin';phase('STOP',elapsed,now)
            elif p in ('TAKEOFF','CLIMB','CRUISE','DECEL','APPROACH'):
                heading=90-math.degrees(math.atan2(clamp(-x/100,-100,100),250))
                local=destination_local(now['position_cm'])
                if mode=='OUTBOUND' and p!='TAKEOFF' and y>40000:
                    heading=placement['yaw_deg']+90+math.degrees(math.atan2(local[0],800 if p in ('CLIMB','CRUISE') else 400))
                if mode=='OUTBOUND' and local[1]>-410 and s['touchdown'] is None:
                    s['error']='Reached lagoon before safe external touchdown';phase('STOP',elapsed,now)
                yaw=clamp(.03*delta(t['heading_deg'],heading)-.03*now['angular_velocity_deg_s'][2],-.5,.5)
                target_roll=clamp(delta(t['heading_deg'],heading)*.6,-22,22) if not wet else 0
                # UE roll convention follows the production test pilot.
                roll=clamp(.04*(target_roll-t['roll_deg'])-.035*now['euler_rates_deg_s'][0],-1,1)
                if p=='TAKEOFF':
                    target_throttle=1;target_pitch=6 if v<28 else 8.5
                    if s['liftoff'] is not None:phase('CLIMB',elapsed,now)
                    if age>65:s['error']='Takeoff deadline';phase('STOP',elapsed,now)
                else:
                    target_speed=38 if p in ('DECEL','APPROACH') else 50
                    desired_vz=-clamp(.1*(t['altitude_m']-1),.25,2) if p=='APPROACH' else clamp(.2*(35-t['altitude_m']),-2,5)
                    if p not in ('DECEL','APPROACH'):desired_vz+=clamp(.3*(v-target_speed),-4,2)
                    speed=max(v,20);support=clamp(math.degrees((mass*9.81/(.5*rho*speed*speed*area)-cl0)/cla),0,10)
                    target_pitch=clamp(support+math.degrees(math.atan2(desired_vz,speed))+.7*(desired_vz-vz),-5,14)
                    error=target_speed-v;raw=s['speed_integral']+.03*error
                    if 0<raw<1 or raw>=1 and error<0 or raw<=0 and error>0:s['speed_integral']=clamp(s['speed_integral']+.01*error*dt,0,1)
                    target_throttle=clamp(s['speed_integral']+.03*error,0,1)
                    if p=='CLIMB' and t['altitude_m']>28 and v>44:phase('CRUISE',elapsed,now)
                    if p=='CRUISE' and (local[1]>-1800 if mode=='OUTBOUND' else age>15):phase('DECEL',elapsed,now)
                    if p=='DECEL' and (v<40 or age>14):phase('APPROACH',elapsed,now)
                    if p in ('DECEL','APPROACH'):target_throttle=0
                error=target_pitch-t['pitch_deg'];rate=now['euler_rates_deg_s'][1]
                raw=.045*error-.035*rate+s['pitch_integral']
                if abs(raw)<1 or raw*error<0:s['pitch_integral']=clamp(s['pitch_integral']+.012*error*dt,-.7,.7)
                pitch=clamp(.045*error-.035*rate+s['pitch_integral'],-1,1)
            if s['phase']=='STOP':
                age=elapsed-s['phase_at']
                target_throttle=0;pitch=roll=yaw=0
                if berth and v>.15:
                    local=destination_local(now['position_cm']);heading=placement['yaw_deg']+90+math.degrees(math.atan2(local[0]-berth['target_body_island_local_m'][0],berth['lookahead_m']))
                    yaw=clamp(delta(t['heading_deg'],heading)/30-now['angular_velocity_deg_s'][2]*.07,-1,1)
                if age>8 and v<.5 and t['engine_mode'] in (0,4) and t['engine_rpm']<5 and wet and abs(t['roll_deg'])<8 and abs(t['pitch_deg'])<12:finish(s['error'] or (None if s['touchdown'] is not None or mode in ('TAXI_IN','TAXI_BERTH') else 'Stopped before completing flight'));return
                if age>90:finish(s['error'] or 'Rollout did not settle within deadline');return
            engine(s['phase'] not in ('DECEL','APPROACH','STOP'),elapsed)
            inject('FLIGHT_PITCH_ROLL',U.Vector(roll,pitch,0));inject('FLIGHT_YAW',yaw);inject('THROTTLE',clamp((target_throttle-now['controls']['throttle'])*8,-1,1))
            if elapsed-s['last_sample']>=.2:
                r['samples'].append(dict(seconds=elapsed,phase=s['phase'],destination_local_m=destination_local(now['position_cm']),target_pitch=target_pitch,target_roll=target_roll,target_throttle=target_throttle,**now));s['last_sample']=elapsed;write()
        except Exception:finish(traceback.format_exc())
    s['handle']=U.register_slate_post_tick_callback(tick);write()
    return json.dumps(dict(result='RUNNING',receipt=str(out/'result.json')))
