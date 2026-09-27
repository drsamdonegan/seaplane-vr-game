"""Verify the finite head correction checkpoint after closing its owned Blender."""
from pathlib import Path
import datetime
import hashlib
import json
import subprocess

root = Path('C:/Users/User/Desktop/seaplane-vr-game')
out = Path('D:/SeaplaneVR-Assets/aircraft/warbird-v001')
folder = out / 'head-fit-04'

def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def evidence(path):
    return {'path': str(path), 'sha256': sha(path)}

manifest = read(folder / 'head-fit-manifest.json')
source = folder / 'Warbird-engine-head-fit.blend'
assert manifest['part_count'] == 1985 and manifest['triangles'] == 4464832
assert len(manifest['assemblies']) == 32
reopened = read(out / 'reopen-head-fit-04-result.json')
assert not reopened.get('isError')
result = reopened['structuredContent']['result']
assert all(status == 'PASS' for status in result['statuses'].values())
assert result['state']['dirty'] is False and result['state']['parts'] == 1985
assert result['temporary_review_objects'] == [] and result['hidden_parts'] == []
audit = read(folder / 'reopen-solid-audit.json')
assert audit['status'] == 'PASS' and not audit['issues'] and not audit['missing_dependencies']
head = read(folder / 'reopen-head-interface-checks.json')
assert head['status'] == 'PASS' and len(head['pairs']) == 108 and not head['failures']
assert len(head['mating_contacts']) == 468 and all(row['pass'] for row in head['mating_contacts'])
assert len(head['opened_interface_checks']) == 90 and len(head['motion_samples']) == 486
assert not any(row['triangle_crossings'] for row in head['opened_interface_checks'] + head['motion_samples'])
original = read(folder / 'reopen-original-head-neighbours.json')
baseline_path = out / 'induction-outlets-03/baseline-head-neighbour-clearance.json'
baseline = read(baseline_path)
assert original['status'] == 'PASS' and len(original['pairs']) == 36 and not original['failures']
assert len(baseline['failures']) == 36
assert {(row['a'], row['b']) for row in original['pairs']} == {(row['a'], row['b']) for row in baseline['failures']}
reports = []
for filename in ('intake-surface-clearance', 'joint-surface-clearance', 'magneto-mount-surface-clearance'):
    path = folder / ('reopen-' + filename + '.json')
    report = read(path)
    assert report['status'] == 'PASS' and not report['failures']
    if filename == 'intake-surface-clearance':
        assert len(report['pairs']) == 324 and len(report['contacts']) == 45
        assert all(row['pass'] for row in report['contacts'])
    reports.append({**evidence(path), 'selected_pairs': len(report['pairs']), 'scope': report['scope']})
service = read(folder / 'reopen-intake-service-samples.json')
bores = read(folder / 'reopen-intake-bore-samples.json')
assert service['status'] == 'PASS' and len(service['samples']) == 108 and not service['failures']
assert bores['status'] == 'PASS' and len(bores['samples']) == 234 and not bores['failures']
placement = read(folder / 'reopen-mechanism-placement.json')
assert placement['status'] == 'PASS' and placement['instance_count'] == 840

preserved = {}
for name, rec in read(out / 'induction-outlets-native-review.json')['preserved'].items():
    if isinstance(rec, dict) and 'sha256' in rec and not name.startswith('journey_') and name != 'package_receipt':
        assert sha(rec['path']) == rec['sha256'], name
        preserved[name] = rec
for rec in manifest['source_files']:
    assert sha(rec['path']) == rec['sha256']
    preserved[Path(rec['path']).parent.name] = rec
journey = root / 'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'
assert sha(journey) == 'c5c9d6646b9cbf01dce14ff851b8c792402a2f4a823704e8064c4ac15c7e109a'
preserved['journey_h230'] = evidence(journey)
selections = [read(path)['packaged_build'] for path in (
    root / 'tools/psvr2/.local/machine.json',
    root.parent / 'seaplane-vr-playtest/tools/psvr2/.local/machine.json')]
assert selections == [r'D:\SeaplaneVR-Builds\home-cliff-join-1\archive\Windows'] * 2
package = root / 'gates/journey-package/build-home-cliff-join-1/package.json'
assert sha(package) == '29cbed9e235db0a0a1bd7da02ea37b953858dff436f1a6509cd5b18d5ff1c208'
preserved.update(normal_main_and_playtest=selections, package_receipt=evidence(package),
                 repair_build='D:/SeaplaneVR-Builds/repair-prototype-2/archive/Windows')
record = {
    'schema': 'aircraft-head-fit-native-review-v1',
    'created_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'result': 'HEAD_INTERFACE_CONSTRUCTION_CHECKPOINT', 'whole_aircraft_complete': False,
    'source': evidence(source), 'parts': 1985, 'assemblies': 32, 'evaluated_triangles': 4464832,
    'new_separate_parts': 36, 'reopen_audit': evidence(folder / 'reopen-solid-audit.json'),
    'head_checks': {**evidence(folder / 'reopen-head-interface-checks.json'),
                    'direct_pairs': 108, 'mating_contact_samples': 468, 'opened_interfaces': 90,
                    'motion_pair_samples': 486, 'scope': head['scope']},
    'original_36_findings': {'baseline': evidence(baseline_path),
                             'corrected': evidence(folder / 'reopen-original-head-neighbours.json'),
                             'status': 'PASS'},
    'retained_interface_reports': reports,
    'intake_service': {**evidence(folder / 'reopen-intake-service-samples.json'),
                       'samples': 108, 'scope': service['scope']},
    'intake_bores': {**evidence(folder / 'reopen-intake-bore-samples.json'), 'samples': 234,
                     'minimum_clear_radius_m': bores['minimum_clear_radius_m'], 'scope': bores['scope']},
    'mechanism_placement': {**evidence(folder / 'reopen-mechanism-placement.json'), 'shared_instances': 840},
    'images_visually_reviewed': [evidence(folder / (name + '.png')) for name in (
        'head_fit_section', 'head_fit_plugs_exploded', 'engine_rear_integrated')],
    'source_hashes': {name: sha(root / 'scripts/aircraft/warbird' / name) for name in (
        'head_fit.py', 'head_fit.json', 'head_fit_review.py', 'author.py')},
    'limitations': manifest['known_incomplete'] + [
        'Discrete static/sampled checks only; no full valve-train dynamics, continuous service paths or manufacturing-fit acceptance.',
        'No new Unreal repair interaction or headset playtest in this source batch.'],
    'preserved': preserved, 'unreal_or_package_changes': False,
}
survey_code = "$taskNative=@(Get-CimInstance Win32_Process | Where-Object { $_.Name -match '^(blender|UnrealEditor.*|SeaplaneVR.*|UnrealBuildTool|AutomationTool|ShaderCompileWorker|UnrealPak|BuildPatchTool)\\.exe$' -or ($_.Name -eq 'dotnet.exe' -and $_.CommandLine -match 'UnrealBuildTool|AutomationTool') } | Select-Object ProcessId,Name,CommandLine); ConvertTo-Json -InputObject $taskNative -Depth 3"
survey = json.loads(subprocess.check_output(['powershell', '-NoProfile', '-Command', survey_code], text=True))
assert survey == [], survey
review_path = out / 'head-fit-native-review.json'
review_path.write_text(json.dumps(record, indent=2) + '\n', encoding='utf-8')
release = {
    'result': 'RELEASED', 'created_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'owner_thread': '01a0d68e-5c16-7840-b3b3-9a4a9859ffe1',
    'next_owner_thread': '01a099e6-8286-7080-9e11-e1a188f77df7',
    'scope': 'Finite cylinder-head valve and spark-plug interface correction',
    'owned_blender_pid_closed': 26312, 'native_processes': survey, 'pending_native_calls': 0,
    'unreal_or_package_changes': False, 'review_receipt': evidence(review_path),
    'preserved': preserved, 'whole_aircraft_complete': False,
}
release_path = out / 'head-fit-native-release.json'
release_path.write_text(json.dumps(release, indent=2) + '\n', encoding='utf-8')
print(json.dumps({'review': str(review_path), 'release': str(release_path),
                  'source_sha256': sha(source), 'native_processes': survey}))
