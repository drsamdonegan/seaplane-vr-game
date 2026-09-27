"""Checkpoint an offline model and read-only native geometry review, including failures."""
from pathlib import Path
import collections,hashlib,json,zipfile
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=R/'artifacts/islands/island_02/departure-model-v001'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
before=read(H/'before.json');protected={p:h for p,h in before['files'].items() if p!='docs/goals/GAME-STATE.md'}
assert all(sha(R/p)==h for p,h in protected.items())
assert sha(Path('C:/Users/User/Desktop/seaplane-vr-playtest/tools/psvr2/.local/machine.json'))==before['external_selector']
assert sha(R/'scripts/game/new_island_rock_patch_native.py')==sha(H/'dispatcher.before.py')
closed=read(H/'editor-exit.json');assert closed['pid']==8504 and closed['exit_code']==0
gate=R/'gates/aaa195-departure-model-1';log=(gate/'editor.log').read_text(errors='replace')
assert 'LogExit: Exiting.' in log and 'Log file closed' in log
assert all(read(H/f'aaa195-{name}-1.json')['actors']==625 for name in ('world','close'))
build=read(H/'build/receipt.json');assert build['exit_code']==0 and sha(H/'build/predict.dll')==build['dll_sha256']
assert all(sha(R/p)==h for p,h in build['inputs'].items())
feedback=read(H/'feedback-summary.json');assert feedback['result']=='MOVING_FEEDBACK_REPLAY_PASS'
assert len(feedback['runs'])==6 and all(r['replay_pass'] for r in feedback['runs'])
scans=[]
for i in (4,5,6,7):
    scan=read(H/f'aaa195-sweep-{i}.json');assert scan['pid']==8504 and scan['parts']==73
    for candidate in scan['candidates']:
        scans.append(dict(run=f'aaa195-sweep-{i}',**candidate))
clear=[r for r in scans if r['blocked_queries']==0 and r['gap_lower_cm']>=50 and r['gap_upper_cm']<=200]
assert len(clear)==2
arrival=read(H/'aaa195-arrival-1.json');assert arrival['parts']==73 and arrival['gap_at']=='end'
assert arrival['candidates'][0]['blocked_queries']==2214
assert all(r['hit']['actor'].endswith('.SeaplaneFloatingJetty_0') for r in arrival['blocked'])
arrival_summary=dict(candidate=arrival['candidates'][0],first_hit_s=min(r['time_s'] for r in arrival['blocked']),last_hit_s=max(r['time_s'] for r in arrival['blocked']),
    blocked_parts=dict(collections.Counter(r['part'] for r in arrival['blocked'])),result='REJECTED_BEFORE_GAMEPLAY')
turn=read(H/'turn-plan.json');arrive=read(H/'arrival-plan.json')
report=dict(result='MOVING_MODEL_VALIDATED_DEPARTURE_CANDIDATES_APPROACH_REJECTED',
    scope='Offline independent integration and read-only current-editor geometry sweeps. No PIE, actor movement or runtime source/asset/configuration changes this stage. No actual arrival/departure/return/packaged-route/headset/performance acceptance.',
    replay=feedback,departure_candidates=scans,clear_close_gap_departure_candidates=clear,arrival=arrival_summary,
    half_turn_policy={k:v for k,v in turn['chosen'].items() if k!='trajectory'},
    half_turn_control_rate_sensitivity=turn['control_rate_sensitivity'],
    quarter_turn_policy={k:v for k,v in arrive['chosen'].items() if k!='trajectory'},
    startup=read(H/'startup-comparison.json'),
    exclusions='73 boxes comprise38 collision hulls and35 saved mesh components. Earlier74-box sweeps additionally included the empty noncolliding runtime GunTracers sphere. Native AAA192 record has zero instance extent; component-name sets otherwise match. Home gangway stays home. Not an exhaustive animated-visual envelope.',
    padding='50cm base plus intersample rotational displacement bound. This does not bound all model, wave, initial-pose, input-rate or interpolation error. No robust berth neighbourhood proven: nearby alternatives were rejected.',
    rejected_models=['replay-from-rest-rejected.json','replay-stop-readback-rejected.json','replay-summary.json'],
    limits='Do not use independent model from rest. Moving replays start at actual8s observations; candidate starts splice measured startup. Six small replay errors are not an uncertainty guarantee. Arrival endpoint lies in nominal close-gap range, but its crossing path hits the jetty and is invalid. Departure must be rechecked from whichever actual pose is reached.',
    protected_files_unchanged=len(protected),editor_exit=closed,world_actors_before_after=625)
(H/'model-summary.json').write_text(json.dumps(report,indent=2)+'\n')
files=[]
for p in sorted(H.glob('aaa195-*')):
    if p.is_file():files.append(('native/'+p.name,p))
for p in sorted(H.glob('*.npz')):files.append(('models/'+p.name,p))
for name in ('turn-plan.json','arrival-plan.json','feedback-summary.json','replay-summary.json','replay-from-rest-rejected.json','replay-stop-readback-rejected.json','aircraft-data.json','data-provenance.json','startup-comparison.json','build-first.log'):
    files.append(('models/'+name,H/name))
for p in sorted((H/'build').iterdir()):
    if p.suffix in ('.h','.cmd','.log','.json','.dll'):files.append(('build/'+p.name,p))
for name in ('GAME-STATE.before.md','dispatcher.before.py'):files.append(('before/'+name,H/name))
for p in sorted(gate.rglob('*')):
    if p.is_file():files.append(('editor/'+p.relative_to(gate).as_posix(),p))
for i in (1,2):files.append((f'inputs/aaa194-turn-{i}.json',H.with_name('departure-readiness-v001')/f'aaa194-turn-{i}/result.json'))
for name in ('turn-pilot.py','turn-pilot-v1-overshoot.py','aaa194-bed-1.json'):
    files.append(('inputs/'+name,H.with_name('departure-readiness-v001')/name))
files.append(('inputs/aaa192-aircraft-geometry.json',Path('D:/SeaplaneVR-Authoring/new-island/jetty-native/aaa192-aircraft-envelope-1/aircraft-geometry.json')))
assert len({name for name,p in files})==len(files)
manifest=[]
with zipfile.ZipFile(H/'evidence.zip','w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for name,p in files:
        z.write(p,name);manifest.append(dict(name=name,bytes=p.stat().st_size,sha256=sha(p)))
with zipfile.ZipFile(H/'evidence.zip') as z:
    assert len(z.namelist())==len(manifest)
    for row in manifest:assert hashlib.sha256(z.read(row['name'])).hexdigest()==row['sha256']
(H/'evidence-manifest.json').write_text(json.dumps(dict(zip_sha256=sha(H/'evidence.zip'),files=manifest),indent=2)+'\n')
print(json.dumps(dict(result=report['result'],protected_files=len(protected),clear_candidates=clear,arrival_blocked=2214,archive_files=len(manifest),archive_bytes=(H/'evidence.zip').stat().st_size,editor_exit=closed),indent=2))
