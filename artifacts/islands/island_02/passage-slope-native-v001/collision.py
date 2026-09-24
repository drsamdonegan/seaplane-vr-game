"""Native/source support-ray fidelity and unchanged central route controls."""
import json
def run(N,s,H):
 U=N.U;V=N.module('make_navigation_scene');P=N.module('probe_journey_spawn');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);cfg=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());assert s['selected']=='Candidate';cp=s['targets']['cliff'];c=U.find_object(None,cp);row=s['after']['actors'][c.get_owner().get_path_name()]['components'][cp];original=s['before']['actors'][c.get_owner().get_path_name()]['components'][cp]['mesh'];candidate=row['mesh'];controls=[([x,y,12],[x,y,-38]) for x in (-10,0,10) for y in (-350,-250,-150,-75,0,40,60,80,100,125,150,190,210)]+[([x,y,12],[x,y,-38]) for x in (-5,0,5) for y in (215,225,235,240)];samples=json.loads((H/'source-probes.json').read_text())['rays'];paired=[];changed=[]
 def select(path):assert c.set_static_mesh(U.load_asset(path)) or c.static_mesh.get_path_name()==path;row['mesh']=c.static_mesh.get_path_name()
 def hit(a,b,ignore):return P.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(ed.get_editor_world(),N.local_world(cfg,a),N.local_world(cfg,b),U.Name('PhysicsActor'),True,ignore,U.DrawDebugTrace.NONE,False))
 try:
  for path in (original,candidate):select(path);paired.append([hit(a,b,[]) for a,b in controls])
  ignore=[a for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors() if a!=c.get_owner()]
  for sample in samples:
   h=hit(sample['start'],sample['end'],ignore);assert h['blocking_hit'] and h['component']==cp;expected=N.local_world(cfg,sample['after']['position_m']);error=(U.Vector(*h['impact_point_cm'])-expected).length();assert error<.15,(error,sample,h);changed.append(dict(source=sample,native=h,error_cm=error))
 finally:select(candidate)
 def stable(h):return {k:v for k,v in h.items() if k not in ('face_index','element_index','serialized_hit_result')}
 # Persist measured evidence even if an unchanged-route assertion fails.
 N.write(H/'collision-observed.json',dict(result='OBSERVED_NOT_ACCEPTED',controls=controls,paired_hits=paired,source_hits=changed,maximum_source_error_cm=max(r['error_cm'] for r in changed)))
 for a,b in zip(*paired):V.C.equal(stable(a),stable(b),'Central route and jetty controls exact')
 proof=dict(result='PASSAGE_SLOPE_COLLISION_PASS',protected_pairs=len(controls),source_rays=len(changed),maximum_error_cm=max(r['error_cm'] for r in changed),paired_hits=paired,source_hits=changed,scope='Complex source/support rays and central route controls; not a played passage, full aircraft sweep or self-intersection proof.');N.write(H/'collision-proof.json',proof);return {k:v for k,v in proof.items() if k not in ('paired_hits','source_hits')}
