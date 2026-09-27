"""Verify the recorded journey/berth evidence and preserve raw native receipts."""
from pathlib import Path
import hashlib,json,math,shutil,zipfile
R=Path('C:/Users/User/Desktop/seaplane-vr-game')
H=R/'artifacts/islands/island_02/berth-arrival-v001'
D=Path('D:/SeaplaneVR-Authoring')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
before=read(H/'before.json')
protected={p:h for p,h in before['files'].items() if p!='docs/goals/GAME-STATE.md'}
assert all(sha(R/p)==h for p,h in protected.items())
assert sha(Path('C:/Users/User/Desktop/seaplane-vr-playtest/tools/psvr2/.local/machine.json'))==before['external_selector']
for p in (H/'input-sources').glob('*'):assert sha(p)==sha(R/'scripts/game'/p.name)
closed=read(H/'editor-exit.json');assert closed['pid']==4020
log=(R/'gates/aaa193-berth-arrival-1/editor.log').read_text(errors='replace')
assert 'LogExit: Exiting.' in log and 'Log file closed' in log
assert closed['exit_code'] is None, 'Inspect unexpected waiter result'
closed.update(normal_shutdown_log=True,os_exit_code_available=False,limit='WaitForExit completed and PID disappeared, but Get-Process waiter returned null ExitCode. Do not claim OS exit0.')
assert read(H/'aaa193-world-1.json')['actors']==read(H/'aaa193-close-1.json')['actors']==625
flights={}
for name,expected in [('aaa193-outbound-2','OUTBOUND_LANDING_PASS'),('aaa193-taxi-in-1','TAXI_IN_PASS'),('aaa193-arrival-1','TAXI_BERTH_STOP_PASS')]:
    r=read(D/'new-island/flight'/name/'result.json');samples=r['samples']
    assert r['pid']==4020 and r['result']==expected and r['error'] is None
    assert all(s['telemetry']['completed_physics_valid'] and s['telemetry']['controls_ready'] and not s['telemetry']['saw_non_finite'] for s in samples)
    assert all(math.isfinite(v) for s in samples for v in s['position_cm'])
    times=[s['telemetry']['completed_simulation_time_seconds'] for s in samples]
    assert all(b>=a for a,b in zip(times,times[1:]))
    end=r['after']['telemetry'];assert end['airspeed_mps']<.5 and end['engine_rpm']<5 and end['wet_probes']>0
    flights[name]=dict(result=expected,samples=len(samples),airborne_seconds=r['airborne_seconds'],final_position_cm=r['after']['position_cm'],final_speed_mps=end['airspeed_mps'])
    if 'outbound' in name:assert 45<r['airborne_seconds']<75
    if 'taxi-in' in name:
        passage=[s for s in samples if 0<=s['destination_local_m'][1]<=135]
        flights[name]['passage']=dict(samples=len(passage),max_abs_x_m=max(abs(s['destination_local_m'][0]) for s in passage),max_abs_pitch_deg=max(abs(s['telemetry']['pitch_deg']) for s in passage),max_abs_roll_deg=max(abs(s['telemetry']['roll_deg']) for s in passage))
        assert len(passage)>100 and flights[name]['passage']['max_abs_x_m']<1
failed=read(D/'new-island/flight/aaa193-outbound-1/result.json')
assert failed['result']=='OUTBOUND_REVIEW_FAIL' and 'align' in failed['error'].lower()
berth=read(D/'new-island/jetty-native/aaa193-berth-watch-1/result.json')
samples=berth['samples'];assert berth['result']=='BERTH_GEOMETRY_PASS' and berth['error'] is None
assert len(samples)>=35 and samples[-1]['seconds']>=10.5
for s in samples:
    assert s['all_part_box_queries']==80 and not s['blocked_parts'] and not s['saw_non_finite']
    assert s['wet_probes']>0 and s['engine_rpm']<5 and s['ground_speed_mps']<.5
    assert 50<=s['nearest_gap_lower_bound_cm']<=s['nearest_gap_upper_bound_cm']<=200
final=read(D/'new-island/jetty-native/aaa193-berth-final-1/result.json')['sample']
assert final['ground_speed_mps']<.001 and final['engine_rpm']==0 and not final['blocked_parts']
surveys={str(i):{k:v for k,v in read(H/('aaa193-exit-survey-%d.json'%i)).items() if k!='blocked'} for i in range(1,6)}
candidate=[a for a in surveys['5']['arcs'] if a['blocked_queries']==0]
assert len(candidate)==1 and candidate[0]['seaward_offset_m']==6 and candidate[0]['outward_offset_m']==.8 and candidate[0]['radius_m']==3
motion=read(H/'motion-manifest.json');assert motion['frame_count']==187 and 4<motion['solver_span_s']<4.2
report=dict(result='ACTUAL_TEN_SECOND_CLOSE_BERTH_PASS_RETURN_OPEN',scope='Current production scene through ordinary input in desktop PIE. No packaged/headset/performance/full-AAA acceptance.',flights=flights,
    berth=dict(samples=len(samples),duration_s=samples[-1]['seconds'],nearest_gap_lower_bound_min_cm=min(s['nearest_gap_lower_bound_cm'] for s in samples),nearest_gap_upper_bound_max_cm=max(s['nearest_gap_upper_bound_cm'] for s in samples),all_part_checks_per_sample=80,final_stationary=final),
    predicted_departure_candidate=candidate[0],departure_candidate_local_m=[-4.831565673465465,218.07070708289427],actual_turn_pass=False,return_flight_pass=False,
    candidate_limits='Fixed-height interpolated 180-degree geometry arc only. Must establish achievable steering radius and new actual berth proximity; do not move or teleport the plane to claim a pass.',
    surveys=surveys,motion=dict(frames=motion['frame_count'],solver_span_s=motion['solver_span_s'],planned_12_second_capture_pass=False),protected_files_unchanged=len(protected),editor_exit=closed,art_physics_or_package_changes=False)
(H/'route-summary.json').write_text(json.dumps(report,indent=2)+'\n')
for source,target in [('aaa193-offshore-capture-1','offshore.png'),('aaa193-arrival-capture-1','arrival.png')]:
    shutil.copyfile(D/'new-island/flight'/source/'cockpit.png',H/target)
# All raw survey rows and owned native receipts/logs. Raw 187 PNG frames remain
# on D with their individual hashes in motion-manifest; the viewing MP4 is tracked.
files=[]
for category,root in [('flight',D/'new-island/flight'),('jetty',D/'new-island/jetty-native'),('walking',D/'environment-gates/native')]:
    for run in sorted(root.glob('aaa193-*')):
        for p in sorted(run.rglob('*')):
            if p.is_file():files.append((category+'/'+run.name+'/'+p.relative_to(run).as_posix(),p))
gate=R/'gates/aaa193-berth-arrival-1'
for p in sorted(gate.rglob('*')):
    if p.is_file():files.append(('editor/'+p.relative_to(gate).as_posix(),p))
for p in sorted(H.glob('aaa193-exit-survey-[1-5].json')):files.append(('surveys/'+p.name,p))
files.append(('surveys/aaa193-bed-survey-1.json',H/'aaa193-bed-survey-1.json'))
manifest=[]
with zipfile.ZipFile(H/'native-evidence.zip','w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for name,p in files:
        z.write(p,name);manifest.append(dict(name=name,bytes=p.stat().st_size,sha256=sha(p)))
with zipfile.ZipFile(H/'native-evidence.zip') as z:
    assert len(z.namelist())==len(manifest)
    for row in manifest:assert hashlib.sha256(z.read(row['name'])).hexdigest()==row['sha256']
(H/'evidence-manifest.json').write_text(json.dumps(dict(zip_sha256=sha(H/'native-evidence.zip'),files=manifest),indent=2)+'\n')
print(json.dumps(dict(result=report['result'],flight_samples=sum(v['samples'] for v in flights.values()),berth_samples=len(samples),protected_files=len(protected),archive_files=len(manifest),editor_exit=closed),indent=2))
