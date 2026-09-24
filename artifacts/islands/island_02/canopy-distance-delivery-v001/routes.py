"""Static editor arch, departure and turning sweeps; not played flight evidence."""
import json
def run(N,s,H,out):
 U=N.U;world=U.get_editor_subsystem(U.UnrealEditorSubsystem).get_editor_world();P=N.module('probe_journey_spawn');cfg=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());rows=[]
 tests=[('arch_in',[0,-90,4],[0,135,4],[8,8,4]),('arch_out',[0,135,4],[0,-90,4],[8,8,4]),('turning',[0,161,4],[0,161.01,4],[30,30,4]),('to_berth',[0,135,2],[0,170,2],[8,8,2]),('offshore',[0,-350,3],[0,-90,3],[8,8,3])]
 for name,start,end,half in tests:
  for complex in (False,True):
   hit=P.hit_record(U,U.SystemLibrary.box_trace_single_by_profile(world,N.local_world(cfg,start),N.local_world(cfg,end),U.Vector(*[x*100 for x in half]),U.Rotator(pitch=0,yaw=cfg['world_transform']['yaw_deg'],roll=0),U.Name('PhysicsActor'),complex,[],U.DrawDebugTrace.NONE,False));rows.append(dict(name=name,start_m=start,end_m=end,half_extent_m=half,complex=complex,hit=hit))
 controls=[]
 for x in (-30,30):
  hit=P.hit_record(U,U.SystemLibrary.box_trace_single_by_profile(world,N.local_world(cfg,[x,30,1.265]),N.local_world(cfg,[x,100,1.265]),U.Vector(600,500,250),U.Rotator(pitch=0,yaw=cfg['world_transform']['yaw_deg'],roll=0),U.Name('PhysicsActor'),True,[],U.DrawDebugTrace.NONE,False));controls.append(hit)
 blocked=[r for r in rows if r['hit']['blocking_hit']];r=dict(result='EDITOR_ARCH_AND_TURN_CLEAR' if not blocked and all(h['blocking_hit'] for h in controls) else 'EDITOR_ROUTE_CONTACT_REVIEW',selected=s['selected'],sweeps=len(rows),blocked=blocked,rows=rows,positive_controls=controls,scope='Static editor boxes:16m wide/8m high arch both ways,60m turning square,berth approach and offshore lane. Sampled margins only; no actual taxi/flight, dynamic jetty or headset acceptance.',whole_goal_accepted=False);N.write(H/('routes-'+s['selected']+'.json'),r);N.write(out/'routes.json',r);return {k:v for k,v in r.items() if k not in ('rows','positive_controls')}
