"""Paired protected routes and changed horizontal source-ray comparisons."""
import json,copy
def run(N,s,H,observe,select):
 U=N.U;V=N.module('make_navigation_scene');P=N.module('probe_journey_spawn');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);cfg=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());assert s['selected']=='Candidate'
 controls=[([x,y,12],[x,y,-38]) for x in (-18,0,18) for y in (-350,-250,-150,-75,0,75,150,190,210)]+[([x,y,12],[x,y,-38]) for x in (-5,0,5) for y in (215,220,225,230,235,240)]
 samples=json.loads((H/'source-probes.json').read_text())['rays']
 def hit(a,b):return P.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(ed.get_editor_world(),N.local_world(cfg,a),N.local_world(cfg,b),U.Name('PhysicsActor'),True,[],U.DrawDebugTrace.NONE,False))
 paired=[];changed=[]
 try:
  for candidate in (False,True):
   select(candidate);paired.append([hit(a,b) for a,b in controls])
  for row in samples:
   h=hit(row['start'],row['end']);assert h['blocking_hit'] and h['component']==s['terrain'];expected=N.local_world(cfg,row['after']['position_m']);error=(U.Vector(*h['impact_point_cm'])-expected).length();assert error<.15,(error,row,h);changed.append(dict(source=row,native=h,error_cm=error))
 finally:select(True)
 def stable(r):return {k:v for k,v in r.items() if k not in ('face_index','element_index','serialized_hit_result')}
 for a,b in zip(*paired):V.C.equal(stable(a),stable(b),'Protected route and jetty controls unchanged')
 proof=dict(result='ARCH_RECESS_COLLISION_PASS',protected_pairs=len(controls),changed_rays=len(changed),maximum_error_cm=max(r['error_cm'] for r in changed),paired_hits=paired,changed_hits=changed,scope='Complex traces only; not played aircraft passage. Source probes are shallow horizontal rays; most movement is deeper.');N.write(H/'collision-proof.json',proof);return {k:v for k,v in proof.items() if k not in ('paired_hits','changed_hits')}
