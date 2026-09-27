"""Read actual collision surface heights around the berth; actors stay fixed."""
import json,math,os
from pathlib import Path

def run(N,H,run_id):
    U=N.U;world=U.get_editor_subsystem(U.UnrealEditorSubsystem).get_game_world()
    assert world and 'UEDPIE_0_L_IslandJourney_V1' in world.get_path_name()
    plane=U.GameplayStatics.get_all_actors_of_class(world,U.SeaplaneJourneyAircraft)[0]
    jetty=N.module('new_island_jetty_native').owned_actors(world)[0]
    ignored=[plane,plane.get_editor_property('gangway'),jetty]
    cfg=json.loads((N.ROOT/'scripts/game/new_island.json').read_text())
    P=N.module('probe_journey_spawn');rows=[]
    for y in range(198,243,2):
        for x in range(-40,41,2):
            a=N.local_world(cfg,[x,y,3]);b=N.local_world(cfg,[x,y,-15])
            hit=P.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,a,b,U.Name('PhysicsActor'),False,ignored,U.DrawDebugTrace.NONE,False))
            rows.append(dict(local_xy_m=[x,y],**hit))
    result=dict(result='NATIVE_BERTH_BED_SAMPLES',pid=os.getpid(),placement=cfg['world_transform'],actual_aircraft=N.pose(plane.get_actor_transform()),jetty=N.pose(jetty.get_actor_transform()),rows=rows,scope='943vertical native simple-profile collision rays at2m spacing from+3 to-15m across both sides of the jetty. Discrete heights only; not continuous clearance or a played exit. Ignore aircraft, fixed home gangway and destination jetty to isolate terrain/rocks.')
    (H/(run_id+'-source.py')).write_bytes(Path(__file__).read_bytes())
    N.write(H/(run_id+'.json'),result)
    return json.dumps(dict(result=result['result'],rays=len(rows),hits=sum(x['blocking_hit'] for x in rows)))
