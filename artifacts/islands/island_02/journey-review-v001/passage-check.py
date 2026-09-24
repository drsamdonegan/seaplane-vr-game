"""Bounded full main-aircraft box sweeps through current collision, without moving actors."""
import math,json
def run(N,H,out):
 U=N.U;ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);world=ed.get_game_world();assert world
 P=N.module('probe_journey_spawn');cfg=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());survey=json.loads((H/'aircraft-envelope.json').read_text());visual_lo,visual_hi=survey['all_mesh_body_bounds_cm'];margin=[50,75,50]
 planes=U.GameplayStatics.get_all_actors_of_class(world,U.SeaplaneJourneyAircraft);assert len(planes)==1;plane=planes[0];assert plane.get_actor_location().y<0
 body=plane.get_editor_property('physics_body');extent=N.xyz(body.get_unscaled_box_extent());inspected=json.loads((H/'physical-root-inspection.json').read_text());assert extent==inspected['extent_cm'];assert N.xyz(body.get_world_transform().scale3d)==[1,1,1]
 lo=[min(visual_lo[i],-extent[i]) for i in range(3)];hi=[max(visual_hi[i],extent[i]) for i in range(3)];center=[(a+b)/2 for a,b in zip(lo,hi)];base_half=[(b-a)/2 for a,b in zip(lo,hi)]
 assert all(-extent[i]>=lo[i]-.01 and extent[i]<=hi[i]+.01 for i in range(3)),'Root must fit the union envelope'
 rows=[]
 def sweep(label,a,b,yaw,pitch=0,roll=0,extra=0,complex=True):
  rot=U.Rotator(pitch=pitch,yaw=cfg['world_transform']['yaw_deg']+yaw,roll=roll);t=U.Transform();t.rotation=rot.quaternion();t.translation=U.Vector();offset=t.transform_location(U.Vector(*center));start=N.local_world(cfg,a)+offset;end=N.local_world(cfg,b)+offset;half=[v+m+extra for v,m in zip(base_half,margin)];hit=P.hit_record(U,U.SystemLibrary.box_trace_single_by_profile(world,start,end,U.Vector(*half),rot,U.Name('PhysicsActor'),complex,[plane],U.DrawDebugTrace.NONE,False));rows.append(dict(label=label,start_local_m=a,end_local_m=b,body_yaw_local_deg=yaw,pitch_deg=pitch,roll_deg=roll,half_size_cm=half,trace_complex=complex,hit=hit))
 # +/-3m lateral centerline displacement, both headings and nine sampled attitudes.
 for complex in (False,True):
  for x in (-3,0,3):
   for inbound in (True,False):
    for pitch in (-6,0,6):
     for roll in (-8,0,8):
      a=[x,-400 if inbound else 190,1.265];b=[x,190 if inbound else -400,1.265];sweep('entrance',a,b,90 if inbound else -90,pitch,roll,complex=complex)
  # A 20m-radius turning circle. One-metre extra box inflation covers five-degree
  # yaw interpolation plus chord sag, in addition to the base clearance margin.
  for direction in (-1,1):
   for j in range(72):
    a=direction*2*math.pi*j/72;b=direction*2*math.pi*(j+1)/72;mid=(a+b)/2
    p=[20*math.cos(a),170+20*math.sin(a),1.265];q=[20*math.cos(b),170+20*math.sin(b),1.265]
    sweep('turn',p,q,math.degrees(mid)+direction*90,extra=100,complex=complex)
  sweep('positive_control_left_wall',[-30,30,1.265],[-30,100,1.265],90,complex=complex)
  sweep('positive_control_right_wall',[30,30,1.265],[30,100,1.265],90,complex=complex)
 controls=[r for r in rows if r['label'].startswith('positive_control')];routes=[r for r in rows if not r['label'].startswith('positive_control')];blocked=[r for r in routes if r['hit']['blocking_hit']]
 result=dict(result='NOMINAL_MAIN_AIRCRAFT_ENVELOPE_CLEAR' if not blocked and all(r['hit']['blocking_hit'] for r in controls) else 'ENVELOPE_REVIEW_CONTACTS',map=N.MAP,world=world.get_path_name(),physical_root_extent_cm=extent,main_aircraft_body_bounds_cm=[lo,hi],base_margin_cm=margin,route_sweeps=len(routes),positive_controls=len(controls),positive_control_hits=sum(r['hit']['blocking_hit'] for r in controls),blocking_route_sweeps=len(blocked),rows=rows,scope='Read-only native box sweeps of all measured main-aircraft static mesh bounds and enclosed physics root. Includes both simple/complex queries, central lane offsets +/-3m, sampled +/-6deg pitch and +/-8deg roll, nominal body height1.265m with50cm vertical margin; level20m-radius turn at local[0,170]. Turn inflation covers bounded yaw interpolation. Not actual flight/taxi, full continuum of attitudes/waves, berth/gangway passage, water-provider coherence or packaged/headset acceptance.',whole_goal_accepted=False)
 N.write(H/'passage-check.json',result);N.write(out/'passage-check.json',result)
 return {k:v for k,v in result.items() if k!='rows'}
