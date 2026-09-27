from pathlib import Path
import datetime
import hashlib
import json
import subprocess

root = Path('C:/Users/User/Desktop/seaplane-vr-game')
out = Path('D:/SeaplaneVR-Assets/aircraft/warbird-v001')

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))

def evidence(path):
    return {'path': str(path), 'sha256': sha(path)}

assemblies = []
specs = [
    ('oil-pump-review-04', 'Warbird-oil-pump.blend', 'oil-pump-manifest.json', 58, 158594,
     'b513955b113662c65481f1853f679c4ed6886790dd697966240babf04a6eddfe',
     [('reopen-surface-clearance.json', 50)],
     ['oil_pump_assembled', 'oil_pump_internals', 'oil_pump_exploded', 'oil_pump_relief_exploded']),
    ('oil-pump-installation-02', 'Warbird-accessory-oil-pump.blend', 'oil-pump-installation-manifest.json', 168, 432564,
     '606d885a84bab8e8892b9ca92f47668435c846eb80ce82e8dd94877d791ca581',
     [('reopen-accessory-surface-clearance.json', 40), ('reopen-pump-surface-clearance.json', 50), ('reopen-mount-surface-clearance.json', 207)],
     ['accessory_oil_installed', 'accessory_oil_detached'])
]
for directory, filename, manifest_name, parts, triangles, expected, surfaces, views in specs:
    folder = out / directory
    source = folder / filename
    manifest = read(folder / manifest_name)
    audit = read(folder / 'reopen-solid-audit.json')
    assert sha(source) == expected
    assert manifest['part_count'] == parts and manifest['triangles'] == triangles
    assert audit['status'] == 'PASS' and audit['part_count'] == parts
    reports = []
    for name, count in surfaces:
        report = read(folder / name)
        assert report['status'] == 'PASS' and len(report['pairs']) == count
        assert not report.get('failures')
        if report.get('mating_contacts'):
            assert len(report['mating_contacts']) == 4
            assert all(item['pass'] for item in report['mating_contacts'])
        reports.append({**evidence(folder / name), 'selected_pairs': count, 'result': report['status'],
                        'mating_contacts': report.get('mating_contacts', [])})
    assemblies.append({'source': evidence(source), 'parts': parts, 'evaluated_triangles': triangles,
                       'reopen_audit': evidence(folder / 'reopen-solid-audit.json'),
                       'surface_reports': reports,
                       'images_visually_reviewed': [evidence(folder / (view + '.png')) for view in views]})

mount = read(out / 'oil-pump-installation-02/reopen-mount-surface-clearance.json')
assert mount['mount_contact_pass'] and abs(mount['mount_face_gap_m']) < 1e-7
layout = read(out / 'oil-pump-layout-03.json')
assert not layout['failures'] and all(item['pass'] for item in layout['checks'])
preserved = {}
for name, path, expected in [
    ('journey_h225', root / 'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap', '029d07fb2507d6940e6bb12cff0762dd5d8071264d4d4fbdeb1968638ae3f022'),
    ('workshop', root / 'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_EngineWorkshop_Prototype.umap', '5dbefe8e97e357e8ae561046beff163e375298bf3e55140df87b599baca32a9b'),
    ('accessory02', out / 'accessory-review-02/Warbird-accessory.blend', '56047b9d10dccb6f078b1835e2f6d70919978c8759d5501b1b546dab923e897a'),
    ('generator02', out / 'generator-review-02/Warbird-generator.blend', '4ea0f5907677f0d81c982e6f2a38ad087f562716896de1c291929e8a6cfdf14d')
]:
    assert sha(path) == expected
    preserved[name] = evidence(path)
selections = [read(path)['packaged_build'] for path in [root / 'tools/psvr2/.local/machine.json', root.parent / 'seaplane-vr-playtest/tools/psvr2/.local/machine.json']]
assert selections == [r'D:\SeaplaneVR-Builds\home-rocky-crown-1\archive\Windows'] * 2
preserved['normal_main_and_playtest'] = selections
preserved['repair_build'] = 'D:/SeaplaneVR-Builds/repair-prototype-2/archive/Windows'
source_files = ['author.py', 'geometry.py', 'review.py', 'oil_pump.py', 'oil_pump.json', 'oil_pump_layout.py', 'oil_pump_installation.py', 'accessory.py', 'accessory.json']
record = {
    'schema': 'aircraft-oil-pump-native-review-v1',
    'created_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'result': 'CONSTRUCTION_CHECKPOINT', 'whole_aircraft_complete': False,
    'assemblies': assemblies,
    'source_hashes': {name: sha(root / 'scripts/aircraft/warbird' / name) for name in source_files},
    'layout': {**evidence(out / 'oil-pump-layout-03.json'), 'checks': len(layout['checks']), 'status': 'PASS'},
    'mount_face_gap_m': mount['mount_face_gap_m'], 'shaft_end_gap_m': mount['shaft_end_gap_m'],
    'corrections': ['Spring wire end-seat interference corrected.', 'Four intentional washer/casting contacts verified with evaluated plane tests.',
                    'Coupling entry shortened 1.9 mm for gearbox shaft shoulder clearance.', 'Flat flange seating ring clears all four bolt heads.',
                    'Exploded framing widened; relief close-up added and ball normals smoothed.'],
    'limitations': ['Original estimated dimensions; not rated engineering.', 'Selected assembled-pose surface checks only; no complete containment, removal sweep or operating simulation.',
                    'Oil tank, pickups, filter, cooler, hoses and engine galleries remain incomplete.', 'Final finish, UVs, LODs and Unreal pump gameplay are unfinished.'],
    'unreal_or_package_changes': False, 'preserved': preserved
}
review_path = out / 'oil-pump-native-review.json'
review_path.write_text(json.dumps(record, indent=2) + '\n', encoding='utf-8')
survey_code = "$taskNative = @(Get-CimInstance Win32_Process | Where-Object { $_.Name -match '^(blender|UnrealEditor.*|SeaplaneVR.*|UnrealBuildTool|AutomationTool|ShaderCompileWorker|UnrealPak|BuildPatchTool)\\.exe$' -or ($_.Name -eq 'dotnet.exe' -and $_.CommandLine -match 'UnrealBuildTool|AutomationTool') } | Select-Object ProcessId,Name,CommandLine); ConvertTo-Json -InputObject $taskNative -Depth 3"
survey = json.loads(subprocess.check_output(['powershell', '-NoProfile', '-Command', survey_code], text=True))
assert survey == [], survey
release = {
    'result': 'RELEASED', 'created_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'owner_thread': '01a0d68e-5c16-7840-b3b3-9a4a9859ffe1',
    'next_owner_thread': '01a099e6-8286-7080-9e11-e1a188f77df7',
    'scope': 'Finite oil-pump source and accessory mounting batch',
    'owned_blender_pid_closed': 8428, 'native_processes': survey,
    'pending_native_calls': 0, 'unreal_or_package_changes': False,
    'review_receipt': evidence(review_path), 'preserved': preserved,
    'whole_aircraft_complete': False
}
(out / 'oil-pump-native-release.json').write_text(json.dumps(release, indent=2) + '\n', encoding='utf-8')
print(json.dumps({'review': str(review_path), 'release': str(out / 'oil-pump-native-release.json'), 'layout_checks': len(layout['checks']), 'native_processes': survey}))
