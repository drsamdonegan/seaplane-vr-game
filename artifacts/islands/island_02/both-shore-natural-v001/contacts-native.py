from pathlib import Path
import json,math
H=Path(__file__).parent
def main(N,s,world):
 U=N.U;Q=N.module('probe_journey_spawn');target=next(x for x in s['rows'] if x['label']=='Island02_Continuous69_Diagnostic');actors=U.get_editor_subsystem(U.EditorActorSubsystem);ignored=[a for a in actors.get_all_level_actors() if a.get_path_name()!=target['actor']];rows=[]
 for row in json.loads((H/'contact-plan.json').read_text())['rows']:
  p=row['world_position_cm'];hit=Q.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,U.Vector(p[0],p[1],500),U.Vector(p[0],p[1],-1500),U.Name('BlockAll'),True,ignored,U.DrawDebugTrace.NONE,False));error=math.dist(hit['impact_point_cm'],p) if hit.get('blocking_hit') else 1e9;rows.append(dict(row,hit=hit,error_cm=error,passed=error<.1))
 r=dict(result='STATIC_SHORE_CONTACTS',rows=rows,failed=sum(not row['passed'] for row in rows),max_error_cm=max(x['error_cm'] for x in rows));N.write(H/'contacts-final.json',r);return {k:v for k,v in r.items() if k!='rows'}
