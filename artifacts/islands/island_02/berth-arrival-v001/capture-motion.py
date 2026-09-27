"""Record a finite actual cockpit sequence without camera or simulation changes."""
import json
import os
import time
import traceback

def run(N,H,run_id):
    U=N.U;world=U.get_editor_subsystem(U.UnrealEditorSubsystem).get_game_world()
    assert world and 'UEDPIE_0_L_IslandJourney_V1' in world.get_path_name()
    assert not getattr(U,'_aaa193_motion_active',False)
    planes=U.GameplayStatics.get_all_actors_of_class(world,U.SeaplaneJourneyAircraft)
    players=U.GameplayStatics.get_all_actors_of_class(world,U.VRExplorerCharacter)
    assert len(planes)==len(players)==1
    plane=planes[0];pawn=players[0];model=plane.get_editor_property('flight_model')
    assert pawn.get_journey_state()==U.ExplorerState.SEATED
    out=H/run_id;out.mkdir(exist_ok=False);(out/'Frames').mkdir()
    r=dict(result='RUNNING',pid=os.getpid(),frames=[],scope='Sequential native SHOT requests of the actual seated cockpit, unchanged game clock. Request timestamps/poses are adjacent to rendered frames, not exact render-thread camera proof. Capture overhead excludes performance claims.')
    state=dict(handle=None,start=time.perf_counter(),last_solver=None,start_solver=None)
    U._aaa193_motion_active=True
    def finish(error=None):
        U.unregister_slate_post_tick_callback(state['handle']);U._aaa193_motion_active=False
        r.update(result='MOTION_REQUESTS_FAIL' if error else 'MOTION_REQUESTS_COMPLETE',error=error)
        N.write(out/'result.json',r)
    def tick(unused):
        try:
            if not U.get_editor_subsystem(U.LevelEditorSubsystem).is_in_play_in_editor():finish('PIE ended');return
            tel=model.get_telemetry();solver=tel.get_editor_property('completed_simulation_time_seconds')
            if state['start_solver'] is None:state['start_solver']=solver
            if solver==state['last_solver']:return
            state['last_solver']=solver
            if pawn.get_journey_state()!=U.ExplorerState.SEATED:finish('Seated state lost');return
            index=len(r['frames'])
            if index>5 and solver-state['start_solver']>=12:finish();return
            if index>=600:finish('Frame-count limit before12simulation seconds');return
            if time.perf_counter()-state['start']>55:finish('Capture deadline');return
            filename=out/'Frames'/('Frame%05d.png'%index)
            r['frames'].append(dict(index=index,solver_seconds=solver,request_wall_seconds=time.perf_counter()-state['start'],position_cm=N.xyz(plane.get_actor_location()),heading_deg=tel.get_editor_property('heading_deg'),image=filename.name))
            U.SystemLibrary.execute_console_command(world,'SHOT filename='+filename.as_posix()+' -nosuffix')
            N.write(out/'result.json',r)
        except Exception:finish(traceback.format_exc())
    state['handle']=U.register_slate_post_tick_callback(tick)
    N.write(out/'result.json',r)
    return json.dumps(dict(result='MOTION_RECORDING',receipt=str(out/'result.json')))
