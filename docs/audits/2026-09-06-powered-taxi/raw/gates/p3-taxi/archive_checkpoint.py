from pathlib import Path
import hashlib,json,subprocess
ROOT=Path(__file__).resolve().parents[2]; OUT=ROOT/'docs/audits/2026-09-06-powered-taxi'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
paths=set()
directories=['gates/p3-taxi','gates/journey-client/journey-taxi-p3-20260906','gates/journey-client/chaos-rendered-p3-20260906/cycle-2','unreal/SeaplaneVR/Saved/Automation/FlightChaosJourney/chaos-rendered-p3-20260906-c2','gates/editor_tests','unreal/SeaplaneVR/Saved/AutomationReports/editor_tests/editor','scripts/game/logs/editor_tests']
directories += [str(p.relative_to(ROOT)) for p in (ROOT/'gates/mcp').glob('p3-taxi-*') if p.is_dir()]
directories += ['unreal/SeaplaneVR/Saved/Automation/JourneyClientTaxi/journey-taxi-p3-20260906-c'+str(i) for i in range(1,4)]
for relative in directories:
 p=ROOT/relative;assert p.is_dir(),str(p);paths.update(f for f in p.rglob('*') if f.is_file() and '__pycache__' not in f.parts)
paths.add(ROOT/'gates/test_build_provenance.json')
changed=subprocess.check_output(['git','diff','--name-only','--','scripts/game','unreal/SeaplaneVR/Source','docs/PSVR2_UNREAL_IMPLEMENTATION_PLAN.md'],cwd=ROOT,text=True).splitlines()
paths.update(ROOT/p for p in changed)
paths.add(ROOT/'unreal/SeaplaneVR/Content/Python/seaplane_toolset/builders.py')
rows=[]
for p in sorted(paths):
 rel=p.relative_to(ROOT);target=OUT/'raw'/rel
 assert p.stat().st_size<100*1024*1024, str(p)
 target.parent.mkdir(parents=True,exist_ok=True)
 if target.exists():assert sha(target)==sha(p), 'Refuse overwrite of changed retained evidence: '+str(p)
 else:target.write_bytes(p.read_bytes())
 rows.append({'path':target.relative_to(OUT).as_posix(),'source':rel.as_posix(),'bytes':p.stat().st_size,'sha256':sha(target)})
for name in ('GAME-PLAN.md','GAME-RUNBOOK.md','GAME-STATE.md'):
 p=ROOT.parent/'Seaplanes/docs/goals'/name;target=OUT/'source/Seaplanes'/name;target.parent.mkdir(parents=True,exist_ok=True)
 if target.exists():assert sha(target)==sha(p),'Source changed during checkpoint'
 else:target.write_bytes(p.read_bytes())
 rows.append({'path':target.relative_to(OUT).as_posix(),'source':'../Seaplanes/docs/goals/'+name,'bytes':p.stat().st_size,'sha256':sha(target)})
manifest={'schema':'powered-taxi-retained-v1','result':'RUDDER_PROPWASH_IMPLEMENTED; TAXI_FAIL_PARKED_3_OF_3; ISOLATED_FLIGHT_PASS','count':len(rows),'bytes':sum(r['bytes'] for r in rows),'whole_game_acceptance':False,'files':rows}
(OUT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8',newline='')
print({k:v for k,v in manifest.items() if k!='files'})