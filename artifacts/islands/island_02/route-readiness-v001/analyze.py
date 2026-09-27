"""Verify recorded ordinary-input route results without running the game."""
from pathlib import Path
import hashlib
import json
import math
import shutil
import zipfile

R = Path('C:/Users/User/Desktop/seaplane-vr-game')
H = R/'artifacts/islands/island_02/route-readiness-v001'
D = Path('D:/SeaplaneVR-Authoring')

def read(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()

expected = {'aaa192-outbound-1':'OUTBOUND_LANDING_PASS', 'aaa192-taxi-in-1':'TAXI_IN_PASS', 'aaa192-arrival-1':'TAXI_BERTH_STOP_PASS'}
flights = {}
for name, outcome in expected.items():
    path = D/'new-island/flight'/name/'result.json'
    result = read(path)
    assert result['pid'] == 19468 and result['result'] == outcome and result['error'] is None
    samples = result['samples']
    assert len(samples) > 100
    times = [s['telemetry']['completed_simulation_time_seconds'] for s in samples]
    assert all(b >= a for a,b in zip(times,times[1:])), 'Completed solver time regressed'
    assert all(s['telemetry']['controls_ready'] and s['telemetry']['completed_physics_valid'] and not s['telemetry']['saw_non_finite'] for s in samples)
    end = result['after']['telemetry']
    assert end['engine_mode'] in (0,4) and end['engine_rpm'] < 5 and end['wet_probes'] > 0 and end['airspeed_mps'] < .5
    assert all(math.isfinite(x) for sample in samples for x in sample['position_cm'])
    flights[name] = dict(result=outcome, samples=len(samples), solver_seconds=times[-1]-times[0], source_sha256=sha(path),
                         final_position_cm=result['after']['position_cm'], final_speed_mps=end['airspeed_mps'], final_rpm=end['engine_rpm'])
    if 'outbound' in name:
        assert 45 <= result['airborne_seconds'] <= 75
        flights[name]['airborne_seconds'] = result['airborne_seconds']
    if 'taxi-in' in name:
        passage = [s for s in samples if 0 <= s['destination_local_m'][1] <= 135]
        assert len(passage) > 100
        assert max(abs(s['destination_local_m'][0]) for s in passage) < 1
        flights[name]['passage_0_to_135_local_y'] = dict(samples=len(passage), max_abs_lateral_m=max(abs(s['destination_local_m'][0]) for s in passage),
            max_abs_pitch_deg=max(abs(s['telemetry']['pitch_deg']) for s in passage), max_abs_roll_deg=max(abs(s['telemetry']['roll_deg']) for s in passage))

berths = []
for name in ('aaa192-berth-read-1','aaa192-berth-read-2'):
    path=D/'new-island/jetty-native'/name/'result.json'
    v=read(path)['sample']
    assert v['all_part_box_queries']==80 and not v['blocked_parts'] and not v['saw_non_finite']
    assert v['wet_probes']>0 and v['ground_speed_mps']<.5 and v['engine_rpm']<5
    berths.append(dict(name=name, source_sha256=sha(path), **{k:v[k] for k in ('aircraft_in_jetty_cm','nearest_gap_lower_bound_cm','nearest_gap_upper_bound_cm','ground_speed_mps','engine_rpm','all_part_box_queries')}))
assert any(v['nearest_gap_lower_bound_cm'] > 200 for v in berths)

before=read(H/'before.json')
protected={p:digest for p,digest in before['files'].items() if p!='docs/goals/GAME-STATE.md'}
changed=[p for p,digest in protected.items() if sha(R/p)!=digest]
assert not changed, changed
exit_record=read(H/'editor-exit.json')
assert exit_record['pid']==19468 and exit_record['exit_code']==0
report=dict(result='OUTBOUND_AND_ARCH_VERIFIED_CLOSE_BERTH_OPEN', scope='Production-map mono PIE, synthetic ordinary movement/input and native collision observations. Not packaged, manual, headset or performance qualification.',
    flights=flights, berth_reads=berths, close_berth_50_to_200cm_pass=False, ten_second_berth_pass=False, return_route_pass=False,
    art_or_physics_changes=False, protected_files_unchanged=len(protected), production_package='new-island-velocity-1', editor_exit=exit_record,
    operational_notes=['First read-only broad hash survey cancelled by terminating owned editor 13972; its full captured world matches delivery after pointer-address normalization.',
      'First action-only ramp injection was consumed by the release guard. Console forced-key trial did not operate it and hit its deadline.',
      'Two ordinary Slate viewport left clicks established release then raised the ramp. Slate M released mooring. No focus/readiness guard edits.',
      'Stage arrival copy changes only workspace/config paths, target Y208->225, and taxi phase Y guard222->240. Original dirty pilot/config preserved.',
      'Arrival stopped clear but outside the strict 50..200cm nearest float/fender envelope. Raw trace-pair upper bounds are conservative; do not report them as exact distance.',
      'Native dispatcher restored; stage arrival helper is not registered. Current package and launchers unchanged.'])
(H/'route-summary.json').write_text(json.dumps(report,indent=2)+'\n')

# Preserve the complete small owned records, logs and native flight screenshots.
roots=[D/'new-island/native/aaa192-current-world-1', D/'new-island/native/aaa192-close-1',
       D/'new-island/gates/route-readiness-v001',D/'new-island/gates/route-readiness-v001-retry']
roots += list((D/'environment-gates/native').glob('aaa192-*'))
roots += list((D/'new-island/flight').glob('aaa192-*'))
roots += list((D/'new-island/jetty-native').glob('aaa192-*'))
entries=[]
with zipfile.ZipFile(H/'native-evidence.zip','w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for root in roots:
        for path in sorted(root.rglob('*')):
            if path.is_file():
                name=path.relative_to(D).as_posix()
                z.write(path,name)
                entries.append(dict(path=name,bytes=path.stat().st_size,sha256=sha(path)))
with zipfile.ZipFile(H/'native-evidence.zip') as z:
    for row in entries:
        data=z.read(row['path'])
        assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
(H/'evidence-manifest.json').write_text(json.dumps(dict(zip_sha256=sha(H/'native-evidence.zip'),files=entries),indent=2)+'\n')
for name,label in [('aaa192-outbound-cockpit-1','outbound'),('aaa192-arch-approach-1','arch'),('aaa192-arrival-cockpit-1','arrival')]:
    shutil.copy2(D/'new-island/flight'/name/'cockpit.png',H/(label+'.png'))
print(json.dumps(report,indent=2))
