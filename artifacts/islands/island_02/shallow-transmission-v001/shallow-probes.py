import json
def run(N,s,H,out):
 U=N.U;P=N.module('probe_journey_spawn');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);cfg=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());rows=[]
 allowed=('Island02_Continuous69_Diagnostic','Island02_EntranceApron01','Island02_CoastShelf03_TRIAL')
 ignored=[a for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors() if a.get_actor_label() not in allowed]
 for x in (-25,-12,0,12,25):
  for y in (190,205,215,225,235):
   a=N.local_world(cfg,[x,y,150]);b=N.local_world(cfg,[x,y,-30]);hit=P.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(ed.get_editor_world(),a,b,U.Name('PhysicsActor'),True,ignored,U.DrawDebugTrace.NONE,False));assert hit['blocking_hit'];rows.append(dict(local_m=[x,y],depth_m=-hit['impact_point_cm'][2]/100,hit=hit))
 N.write(H/'shallow-probes.json',dict(result='SHALLOW_COLUMNS_MEASURED',rows=rows));return dict(result='SHALLOW_COLUMNS_MEASURED',rows=[dict(local_m=x['local_m'],depth_m=x['depth_m'],component=x['hit']['component']) for x in rows])
