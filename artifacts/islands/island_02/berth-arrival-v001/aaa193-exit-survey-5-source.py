"""Read-only conservative per-part swept clearance for possible berth exit arcs."""
import itertools
import json
import math
import re
from pathlib import Path

def run(N,H,run_id):
    (H/(run_id+'-source.py')).write_bytes(Path(__file__).read_bytes())
    U=N.U
    world=U.get_editor_subsystem(U.UnrealEditorSubsystem).get_game_world()
    assert world and 'UEDPIE_0_L_IslandJourney_V1' in world.get_path_name()
    planes=U.GameplayStatics.get_all_actors_of_class(world,U.SeaplaneJourneyAircraft)
    assert len(planes)==1
    plane=planes[0];body=plane.get_editor_property('physics_body');bt=body.get_world_transform()
    velocity=body.get_physics_linear_velocity()
    assert math.sqrt(velocity.x**2+velocity.y**2+velocity.z**2)<20, 'Inspect from the actual stationary berth'
    assert plane.get_actor_location().y>300000, 'Destination arrival required'
    mesh=body.get_collision_mesh();parts=[]
    def bounds(name,vertices):
        parts.append((name,[min(v[k] for v in vertices) for k in range(3)],[max(v[k] for v in vertices) for k in range(3)]))
    for i,e in enumerate(mesh.get_editor_property('body_setup').get_editor_property('agg_geom').get_editor_property('convex_elems')):
        value=e.export_text()
        assert 'Transform=(Rotation=(X=0.000000,Y=0.000000,Z=0.000000,W=1.000000),Translation=(X=0.000000,Y=0.000000,Z=0.000000),Scale3D=(X=1.000000,Y=1.000000,Z=1.000000))' in value
        vertices=[list(map(float,v)) for v in re.findall(r'\(X=([-0-9.]+),Y=([-0-9.]+),Z=([-0-9.]+)\)',value.split(',IndexData=')[0])]
        bounds('hull_'+str(i),vertices)
    gangway=plane.get_editor_property('gangway')
    # The home gangway is explicitly world-anchored (SeaplaneGangway.h), not
    # aircraft-mounted. Keep it stationary; it must not be swept with the plane.
    anchored=[c for c in gangway.get_components_by_class(U.StaticMeshComponent) if c.static_mesh]
    assert len(anchored)==6
    assert all(math.dist(N.xyz(c.get_world_location()),N.xyz(bt.translation))>100000 for c in anchored)
    for actor in (plane,):
        for c in actor.get_components_by_class(U.StaticMeshComponent):
            if not c.static_mesh or c.static_mesh==mesh: continue
            box=c.static_mesh.get_bounding_box();ct=c.get_world_transform()
            vertices=[N.xyz(bt.inverse_transform_location(ct.transform_location(U.Vector(*v)))) for v in itertools.product(*zip(N.xyz(box.min),N.xyz(box.max)))]
            bounds(c.get_path_name(),vertices)
    assert len(parts)==74,len(parts)
    rot=bt.rotation.rotator();start=N.xyz(bt.translation);h0=math.radians(rot.yaw)
    P=N.module('probe_journey_spawn');ignored=[plane,gangway];all_rows=[];summaries=[]
    actual_start=list(start)
    placement=json.loads((N.ROOT/'scripts/game/new_island.json').read_text())['world_transform']
    lane=math.radians(placement['yaw_deg']+90)
    across=math.radians(placement['yaw_deg'])
    for seaward,outward,radius in ((5,.8,2),(5,.8,3),(6,.8,3),(5,1,3)):
        # Hypothetical route analysis only. No aircraft/actor transforms are set.
        start=[actual_start[0]-seaward*100*math.cos(lane)-outward*100*math.cos(across),actual_start[1]-seaward*100*math.sin(lane)-outward*100*math.sin(across),actual_start[2]]
        rows=[]
        def point(h):return U.Vector(start[0]+radius*100*(math.sin(h)-math.sin(h0)),start[1]-radius*100*(math.cos(h)-math.cos(h0)),start[2])
        for j in range(36):
            ha=h0+math.radians(j*5);hb=h0+math.radians((j+1)*5);hm=(ha+hb)/2
            qrot=U.Rotator(pitch=rot.pitch,yaw=math.degrees(hm),roll=rot.roll)
            transform=U.Transform();transform.rotation=qrot.quaternion();transform.translation=U.Vector()
            for name,lo,hi in parts:
                centre=[(a+b)/2 for a,b in zip(lo,hi)]
                far=math.sqrt(sum(max(abs(a),abs(b))**2 for a,b in zip(lo,hi)))
                # 2*sin(delta/2)*radius bounds any part's rotation from the midpoint;
                # circle sag bounds the curved body origin between segment endpoints.
                padding=25+2*far*math.sin(math.radians(1.25))+radius*100*(1-math.cos(math.radians(2.5)))
                offset=transform.transform_location(U.Vector(*centre))
                extent=U.Vector(*[(b-a)/2+padding for a,b in zip(lo,hi)])
                hit=P.hit_record(U,U.SystemLibrary.box_trace_single_by_profile(world,point(ha)+offset,point(hb)+offset,extent,qrot,U.Name('PhysicsActor'),False,ignored,U.DrawDebugTrace.NONE,False))
                if hit['blocking_hit']:rows.append(dict(segment=j,part=name,padding_cm=padding,hit=hit))
        summaries.append(dict(seaward_offset_m=seaward,outward_offset_m=outward,radius_m=radius,queries=36*len(parts),blocked_queries=len(rows)))
        all_rows.extend(dict(seaward_offset_m=seaward,outward_offset_m=outward,radius_m=radius,**row) for row in rows)
    result=dict(result='CANDIDATE_BERTH_EXIT_ARC_SURVEY',pid=__import__('os').getpid(),actual_start=N.pose(bt),parts=len(parts),anchored_home_components=[c.get_path_name() for c in anchored],arcs=summaries,blocked=all_rows,scope='Hypothetical starts5/6m seaward and0.8/1m outward of actual berth, guided by native bed survey and specific fender contacts. Read-only conservative fixed-height swept geometry with25cm base margin plus turn-interpolation inflation. No actors moved. Six world-anchored home gangway components stay fixed. No actual arrival, turn, dynamic-wave or speed/steering feasibility claim. A blocked box is not proof of exact hull contact.')
    N.write(H/(run_id+'.json'),result)
    return json.dumps({k:v for k,v in result.items() if k!='blocked'})
