"""Verify the bounded AAA194 experiment and preserve native receipts, including failures."""
from pathlib import Path
import hashlib,json,math,shutil,zipfile
R=Path('C:/Users/User/Desktop/seaplane-vr-game')
H=R/'artifacts/islands/island_02/departure-readiness-v001'
D=Path('D:/SeaplaneVR-Authoring')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
before=read(H/'before.json')
protected={p:h for p,h in before['files'].items() if p!='docs/goals/GAME-STATE.md'}
assert all(sha(R/p)==h for p,h in protected.items())
assert sha(Path('C:/Users/User/Desktop/seaplane-vr-playtest/tools/psvr2/.local/machine.json'))==before['external_selector']
closed=read(H/'editor-exit.json');assert closed['pid']==21400 and closed['exit_code']==0
log=(R/'gates/aaa194-departure-readiness-1/editor.log').read_text(errors='replace')
assert 'LogExit: Exiting.' in log and 'Log file closed' in log
assert 'JOURNEY_MOOR_CHANGED captured=0' in log
assert read(H/'aaa194-world-1.json')['actors']==read(H/'aaa194-close-1.json')['actors']==625
flights={}
for name,expected in [('aaa194-outbound-1','OUTBOUND_LANDING_PASS'),('aaa194-taxi-in-1','TAXI_IN_PASS')]:
    r=read(D/'new-island/flight'/name/'result.json');samples=r['samples']
    assert r['pid']==21400 and r['result']==expected and r['error'] is None
    assert all(s['telemetry']['completed_physics_valid'] and s['telemetry']['controls_ready'] and not s['telemetry']['saw_non_finite'] for s in samples)
    assert all(math.isfinite(v) for s in samples for v in s['position_cm'])
    times=[s['telemetry']['completed_simulation_time_seconds'] for s in samples]
    assert all(b>=a for a,b in zip(times,times[1:]))
    assert all(sha(R/p)==h for p,h in r['input_sha256'].items())
    end=r['after']['telemetry'];assert end['airspeed_mps']<.5 and end['engine_rpm']<5 and end['wet_probes']>0
    flights[name]=dict(result=expected,samples=len(samples),airborne_seconds=r['airborne_seconds'])
    if 'outbound' in name:assert 45<r['airborne_seconds']<75
    if 'taxi-in' in name:
        passage=[s for s in samples if 0<=s['destination_local_m'][1]<=135]
        flights[name]['passage']=dict(samples=len(passage),max_abs_x_m=max(abs(s['destination_local_m'][0]) for s in passage),max_abs_pitch_deg=max(abs(s['telemetry']['pitch_deg']) for s in passage),max_abs_roll_deg=max(abs(s['telemetry']['roll_deg']) for s in passage))
        assert len(passage)>100 and flights[name]['passage']['max_abs_x_m']<1
turns=[read(H/f'aaa194-turn-{i}-analysis.json') for i in (1,2)]
assert all(r['result']=='TURN_REVIEW_FAIL' for r in turns)
assert turns[0]['blocked_samples']==0 and turns[1]['blocked_samples']==3
assert turns[0]['error']=='Did not complete near-full turn'
assert turns[1]['error']=='Deep-lagoon turn envelope'
for i in (1,2):
    survey=read(H/f'aaa194-turn-survey-{i}.json')
    assert survey['parts']==74 and len(survey['arcs'])==4
    assert all(a['queries']==5328 and a['blocked_queries']==0 for a in survey['arcs'])
bed=read(H/'aaa194-bed-1.json');assert len(bed['rows'])==943
assert sum(s['blocking_hit'] for s in bed['rows'])==762
final=read(D/'new-island/jetty-native/aaa194-final-clearance-1/result.json')['sample']
assert final['all_part_box_queries']==80 and not final['blocked_parts'] and final['ground_speed_mps']<.001 and final['engine_rpm']<5
report=dict(result='TURN_MEASURED_STOPPING_REJECTED_RETURN_OPEN',scope='Current production desktop PIE ordinary-input diagnostics. No accepted berth departure, packaged route, headset or full-AAA pass.',
    flights=flights,turns=turns,terrain_rays=943,terrain_hits=762,final_clearance=final,
    candidate_three_metre_turn_demonstrated=False,actual_berth_departure_pass=False,return_flight_pass=False,
    interpretation='Full-rudder sections fit roughly7.4/8.3m circles with nonzero residual. Startup and powered heading braking/coast add substantial travel. Fixed-radius static arcs are not adequate preflight for the complete real manoeuvre. Trial2 crosses its guarded envelope and has3 sampled propeller-box contacts while coasting; exact mesh impact is not established. Final rest has80clear component queries.',
    protected_files_unchanged=len(protected),editor_exit=closed,art_physics_or_package_changes=False)
(H/'route-summary.json').write_text(json.dumps(report,indent=2)+'\n')
shutil.copyfile(D/'new-island/flight/aaa194-arch-capture-1/cockpit.png',H/'actual-arch.png')
files=[]
for category,root in [('flight',D/'new-island/flight'),('jetty',D/'new-island/jetty-native'),('walking',D/'environment-gates/native')]:
    for run in sorted(root.glob('aaa194-*')):
        for p in sorted(run.rglob('*')):
            if p.is_file():files.append((category+'/'+run.name+'/'+p.relative_to(run).as_posix(),p))
gate=R/'gates/aaa194-departure-readiness-1'
for p in sorted(gate.rglob('*')):
    if p.is_file():files.append(('editor/'+p.relative_to(gate).as_posix(),p))
for p in sorted(H.glob('aaa194-*')):
    if p.is_file():files.append(('stage/'+p.name,p))
    elif p.is_dir():
        for q in sorted(p.rglob('*')):
            if q.is_file():files.append(('stage/'+q.relative_to(H).as_posix(),q))
for name in ('GAME-STATE.before.md','dispatcher.before.py'):
    files.append(('before/'+name,H/name))
manifest=[]
with zipfile.ZipFile(H/'native-evidence.zip','w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for name,p in files:
        z.write(p,name);manifest.append(dict(name=name,bytes=p.stat().st_size,sha256=sha(p)))
with zipfile.ZipFile(H/'native-evidence.zip') as z:
    assert len(z.namelist())==len(manifest)
    for row in manifest:assert hashlib.sha256(z.read(row['name'])).hexdigest()==row['sha256']
(H/'evidence-manifest.json').write_text(json.dumps(dict(zip_sha256=sha(H/'native-evidence.zip'),files=manifest),indent=2)+'\n')
print(json.dumps(dict(result=report['result'],flights=flights,turn_results=[r['result'] for r in turns],protected_files=len(protected),archive_files=len(manifest),editor_exit=closed),indent=2))
