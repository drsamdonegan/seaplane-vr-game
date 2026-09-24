"""Read-only, complete native first-hit diagnosis; records all failures without acceptance."""
from pathlib import Path
import json,math,os,gzip
H=Path(__file__).parent
def run(N,run_id):
    U=N.U;s=getattr(U,'_island02_cliff_cage_v61',None);assert s and s['pid']==os.getpid()
    out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False)
    q=json.loads((H/'native-config.json').read_text());p=json.loads((N.ROOT/q['terrain']).read_text())
    V=N.module('make_navigation_scene');world=N.clean_world(False)
    V.C.equal(N.module('assign_production_cockpit').observe(U,V),s['after'],'Read-only owned57 preview')
    rayset=json.loads((H/'source-contact-rays.json').read_text());probe=N.module('probe_journey_spawn');records=[]
    for ray in rayset['rays']:
        hit=probe.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,N.local_world(p,ray['start_m']),N.local_world(p,ray['end_m']),U.Name('PhysicsActor'),True,[],U.DrawDebugTrace.NONE,False))
        label=s['after']['actors'].get(hit.get('actor'),{}).get('label')
        error=math.dist(hit['impact_point_cm'],N.xyz(N.local_world(p,ray['hit_m']))) if hit['blocking_hit'] else None
        records.append(dict(ray=ray,hit=hit,expected_actor_label='Island02_'+ray['mesh'],actual_actor_label=label,error_cm=error,actor_matches=label=='Island02_'+ray['mesh']))
    failures=[r for r in records if not r['actor_matches'] or r['error_cm'] is None or r['error_cm']>=2]
    result=dict(result='NATIVE61_CONTACT_DIAGNOSIS_NOT_ACCEPTANCE',pid=os.getpid(),queries=len(records),failures=failures,maximum_error_cm=max(r['error_cm'] or 0 for r in records))
    N.write(out/'all-contacts.json',records);N.write(out/'result.json',result);return json.dumps(result)
