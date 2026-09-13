"""Inspect and drive the existing PIE character through the resized cove.

Transient native movement and ordinary journey actions only; never teleport,
change focus checks, alter physics settings, or save the PIE world.
"""
from pathlib import Path
import json,os,time,traceback
import unreal as U
ROOT=Path(__file__).resolve().parents[2]

def main(mode,run_id):
    if mode not in ['INSPECT','INPUT_INFO','RESUME','WALK_PIER','WALK_APPROACH','WALK_SHORE','WALK_EDGE','WALK_EDGE_ALONG','LOOK_EDGE','LOOK_SHORE','BOARD','EXIT']:
        raise RuntimeError('Supported PIE review action required')
    level=U.get_editor_subsystem(U.LevelEditorSubsystem)
    if not level.is_in_play_in_editor():raise RuntimeError('Existing PIE required')
    world=U.get_editor_subsystem(U.UnrealEditorSubsystem).get_game_world()
    players=U.GameplayStatics.get_all_actors_of_class(world,U.VRExplorerCharacter)
    planes=U.GameplayStatics.get_all_actors_of_class(world,U.SeaplaneJourneyAircraft)
    if len(players)!=1 or len(planes)!=1:raise RuntimeError('One real explorer and aircraft required')
    out=Path('D:/SeaplaneVR-Authoring/environment-gates/native')/run_id
    out.mkdir(exist_ok=False)
    pawn=players[0];plane=planes[0];move=pawn.get_component_by_class(U.CharacterMovementComponent)
    def vec(v):return [v.x,v.y,v.z]
    def observe():
        access=plane.get_editor_property('gangway').get_dock_access()
        return dict(world=world.get_path_name(),pawn=pawn.get_path_name(),position=vec(pawn.get_actor_location()),
            velocity=vec(pawn.get_velocity()),journey_state=str(pawn.get_journey_state()),flat=pawn.is_flat_development_mode(),
            movement_mode=str(move.get_editor_property('movement_mode')),aircraft=plane.get_path_name(),
            aircraft_position=vec(plane.get_actor_location()),dock_valid=access.get_editor_property('valid'),
            dock_reason=access.get_editor_property('reason'),approach_floor=vec(access.get_editor_property('approach_floor_world').translation),
            gangway_state=str(plane.get_editor_property('gangway').get_gangway_state()),gangway_message=plane.get_editor_property('gangway').get_gangway_message())
    r=dict(mode=mode,pid=os.getpid(),before=observe(),scope='PIE native character review; no headset or packaged full-journey claim')
    if mode=='INPUT_INFO':
        r['subsystem_api_names']=[n for n in dir(U) if 'subsystem' in n.lower() or 'local_player' in n.lower()]
        r['api']={name:{n:str(getattr(getattr(U,name),n).__doc__) for n in dir(getattr(U,name)) if any(k in n.lower() for k in ['inject','input_action_value','sub_system_from','local_player'])} for name in ['SubsystemLibrary','EnhancedInputLocalPlayerSubsystem','EnhancedInputLibrary','InputActionValue'] if hasattr(U,name)}
        (out/'api.json').write_text(json.dumps(r,indent=2),encoding='utf-8')
        r['actions']={str(k):dict(path=v.get_path_name(),value_type=str(v.get_editor_property('value_type'))) for k,v in pawn.get_editor_property('input_config').get_editor_property('actions').items()}
        r['flight_methods']=[n for n in dir(plane.get_editor_property('flight_model')) if any(k in n for k in ['telemetry','engine','velocity'])]
        r['object_iteration']={n:str(getattr(U,n).__doc__) for n in dir(U) if n in ['ObjectIterator','get_objects_of_class','get_objects_with_outer']}
        r['input_subsystems']=[dict(path=o.get_path_name(),outer=o.get_outer().get_path_name()) for o in U.ObjectIterator(U.EnhancedInputLocalPlayerSubsystem)]
        r['telemetry']=plane.get_editor_property('flight_model').get_telemetry().export_text()
    if mode=='RESUME':r['action_accepted']=pawn.confirm_sitting_or_resume()
    if mode=='BOARD':r['action_accepted']=pawn.request_board()
    if mode=='EXIT':r['action_accepted']=pawn.request_exit()
    if mode=='LOOK_SHORE':pawn.get_controller().set_control_rotation(U.Rotator(pitch=-5,yaw=-90,roll=0))
    if mode=='LOOK_EDGE':
        if not pawn.is_flat_development_mode():raise RuntimeError('Desktop inspection camera only')
        camera=pawn.get_component_by_class(U.CameraComponent)
        r['camera_before']=vec(camera.get_world_location())
        # The desktop HMD camera deliberately ignores controller pitch.
        # Rotate only the transient camera; capsule and walking physics are unchanged.
        camera.set_world_rotation(U.Rotator(pitch=-45,yaw=90,roll=0),False,False)
        r['camera_inspection_rotation']=[-45,90,0]
    if mode in ['WALK_PIER','WALK_APPROACH','WALK_SHORE','WALK_EDGE','WALK_EDGE_ALONG']:
        if getattr(U,'_cosy_walk_active',False):raise RuntimeError('Existing movement operation')
        if pawn.get_journey_state() not in [U.ExplorerState.ON_FOOT,U.ExplorerState.APPROACHING]:raise RuntimeError('Resume ordinary walking first')
        # Reach the crossarm centreline before turning; a diagonal cuts the L's water-side corner.
        if not r['before']['dock_valid']:raise RuntimeError('Valid native dock access required')
        target=([3581.6251525878906,-19000] if mode=='WALK_SHORE' else [3581.6251525878906,r['before']['approach_floor'][1]] if mode=='WALK_PIER' else r['before']['approach_floor'][:2])
        if mode=='WALK_EDGE':target=[2500,-17700]
        if mode=='WALK_EDGE_ALONG':target=[1500,-17700]
        r.update(result='RUNNING',target_xy=target,samples=[])
        state=dict(started=time.perf_counter(),last_sample=-1,handle=None,active=True)
        U._cosy_walk_active=True
        def write(): (out/'result.json').write_text(json.dumps(r,indent=2),encoding='utf-8')
        def finish(error=None):
            if not state['active']:return
            state['active']=False;U._cosy_walk_active=False
            U.unregister_slate_post_tick_callback(state['handle'])
            move.stop_movement_immediately()
            r.update(result='FAIL' if error else 'NATIVE_WALK_PASS',error=error,after=observe());write()
        def tick(dt):
            try:
                elapsed=time.perf_counter()-state['started'];now=observe()
                if elapsed>45:finish('Timed out before target');return
                if pawn.get_journey_state() not in [U.ExplorerState.ON_FOOT,U.ExplorerState.APPROACHING]:finish('Journey state left walking');return
                if move.get_editor_property('movement_mode')!=U.MovementMode.MOVE_WALKING:finish('Lost walking support');return
                x,y=now['position'][:2];dx,dy=target[0]-x,target[1]-y;distance=(dx*dx+dy*dy)**.5
                if elapsed-state['last_sample']>.2:r['samples'].append(dict(seconds=elapsed,**now));state['last_sample']=elapsed;write()
                if distance<8:finish();return
                pawn.add_movement_input(U.Vector(dx/distance,dy/distance,0),min(1,distance/35),False)
            except Exception:finish(traceback.format_exc())
        state['handle']=U.register_slate_post_tick_callback(tick);write()
        return json.dumps(dict(result='RUNNING',receipt=str(out/'result.json'),target_xy=target))
    r['after']=observe()
    (out/'result.json').write_text(json.dumps(r,indent=2),encoding='utf-8')
    return json.dumps(r)
