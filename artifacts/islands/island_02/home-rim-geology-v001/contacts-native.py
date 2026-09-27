from pathlib import Path
import json,math
H=Path(__file__).parent
def main(N,s,world):
 U=N.U;Q=N.module('probe_journey_spawn');actors=U.get_editor_subsystem(U.EditorActorSubsystem);allactors=actors.get_all_level_actors();rows=[]
 for ray in json.loads((H/'contact-rays17.json').read_text()):
  target=next(t for t in s['targets'] if t['key']==ray['key']);allowed={r['actor'] for r in target['matches'] if 'COLQ' in r['label']};ignored=[a for a in allactors if a.get_path_name() not in allowed];hit=Q.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,U.Vector(*ray['start_cm']),U.Vector(*ray['end_cm']),U.Name('BlockAll'),True,ignored,U.DrawDebugTrace.NONE,False));error=math.dist(ray['expected_cm'],hit['impact_point_cm']) if hit.get('blocking_hit') else None;rows.append(dict(ray,hit=hit,error_cm=error,passed=error is not None and error<1))
 proof=dict(result='STATIC_CLIFF_CONTACTS_PASS' if all(r['passed'] for r in rows) else 'STATIC_CLIFF_CONTACTS_NEED_REVIEW',rays=len(rows),failed=sum(not r['passed'] for r in rows),maximum_error_cm=max((r['error_cm'] for r in rows if r['error_cm'] is not None),default=None),rows=rows,flight_tests=False);N.write(H/'contacts-final.json',proof);return {k:v for k,v in proof.items() if k!='rows'}
