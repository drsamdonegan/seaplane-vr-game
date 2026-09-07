"""Retain the completed native shadow comparisons and saved policy evidence."""
from pathlib import Path
import gzip
import hashlib
import json
import re
import shutil
import subprocess
import zipfile
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'docs/audits/2026-09-08-shadow-policy'
RUNS = ['shadow-attribution-inspect-1', 'shadow-forest-cost-1',
        'shadow-forest-cost-2', 'shadow-forest-cost-3', 'shadow-pines-cost-1',
        'shadow-cascade-cost-1', 'shadow-policy-baseline-1',
        'shadow-policy-preview-1', 'shadow-policy-save-1', 'shadow-policy-finish-1',
        'shadow-policy-fresh-audit-1', 'shadow-policy-fresh-view-1',
        'shadow-policy-fresh-finish-1']


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def write(path, data):
    path.write_text(json.dumps(data, indent=2) + '\n', encoding='utf-8')


def world(path):
    value = json.loads(gzip.decompress(path.read_bytes()))
    # Only the process address in Unreal's Color repr changes on a fresh editor.
    actor = '/Game/SeaplaneVR/Maps/L_IslandJourney_V1.L_IslandJourney_V1:PersistentLevel.DirectionalLight_0'
    color = value['actors'][actor]['components'][actor + '.LightComponent0']['lighting_settings']
    assert re.fullmatch(r"<Struct 'Color' \(0x[0-9A-Fa-f]+\) \{b: 255, g: 255, r: 255, a: 255\}>", color['light_color'])
    color['light_color'] = re.sub(r'0x[0-9A-Fa-f]+', 'PROCESS_ADDRESS', color['light_color'])
    return value


assert not (OUT / 'evidence.zip').exists(), 'Preserve completed archive'
receipts = {name: read(ROOT / 'gates/mcp' / name / 'result.json') for name in RUNS}
initial = receipts[RUNS[0]]
assert initial['result'] == 'SHADOW_INSPECTED' and not initial['observation_errors']
baseline_world = world(ROOT / 'gates/mcp/shadow-cascade-cost-1/world-before.json.gz')
assert len(baseline_world['actors']) == 335
for name in RUNS[1:6]:
    row = receipts[name]
    assert row['result'] == ('FAIL' if name == 'shadow-forest-cost-2' else 'SHADOW_DIAGNOSTIC_PASS')
    assert not row['restore_errors'] and not row['dirty_after']
    assert row['original_camera'] == row['restored_camera']
    folder = ROOT / 'gates/mcp' / name
    assert world(folder / 'world-before.json.gz') == world(folder / 'world-after.json.gz') == baseline_world
for name in RUNS[6:]:
    row = receipts[name]
    assert row['result'].endswith('_PASS') and not row['dirty_after']
    assert row['packages'] == initial['packages']
    assert world(ROOT / 'gates/mcp' / name / 'world-after.json.gz') == baseline_world
fresh = receipts['shadow-policy-fresh-audit-1']
assert fresh['pid'] == 40716 and fresh['startup_cvar_verified']
assert fresh['cvars_before']['r.Shadow.LODDistanceFactor.CascadeScale'] == '1'
policy = read(ROOT / 'scripts/game/shadow_policy.json')
config = ROOT / policy['config']
old = (ROOT / 'gates/mcp/shadow-policy-save-1/DefaultEngine-before.ini').read_bytes()
marker = b'[SystemSettings]\r\n'
assert old.count(marker) == 1
assert config.read_bytes() == old.replace(marker, marker + b'r.Shadow.LODDistanceFactor.CascadeScale=1\r\n')
assert sha(config) == policy['saved_config_sha256'] == fresh['config_sha256']
content = ROOT / 'unreal/SeaplaneVR/Content'
packages = {p.relative_to(content).as_posix(): sha(p) for p in content.rglob('*')
            if p.suffix in ['.umap', '.uasset']}
assert packages == initial['packages'] and len(packages) == 1251
protected = read(ROOT / 'docs/audits/2026-09-07-shore-rocks/unrelated-preserved.json')
assert all(sha(ROOT / path) == value for path, value in protected.items())
builder = 'unreal/SeaplaneVR/Content/Python/seaplane_toolset/builders.py'
assert (ROOT / builder).read_bytes().startswith(subprocess.check_output(['git', 'show', '4518d436:' + builder], cwd=ROOT))
exits = [read(ROOT / p) for p in ['gates/shadow-attribution/editor-1/exit.json',
                                'gates/shadow-policy/fresh-1/exit.json']]
assert {x['pid'] for x in exits} == {37712, 40716}
assert all(x['normal_exit'] and x['process_absent'] for x in exits)
performance = {}
csv_folder = ROOT / 'unreal/SeaplaneVR/Saved/Profiling/CSV'
for name in ['shadow-forest-cost-3', 'shadow-pines-cost-1', 'shadow-cascade-cost-1']:
    row = read(ROOT / 'gates/shadow-attribution' / (name + '-performance.json'))
    assert len(row['profiles']) == 6
    for capture in row['profiles']:
        assert capture['raw_frames'] == 480 and capture['kept_frames'] == 470
        assert sha(csv_folder / capture['file']) == capture['sha256']
    performance[name] = row
write(OUT / 'performance.json', performance)
images = []
for folder, count in [('before', 6), ('preview-1', 6), ('final', 2)]:
    paths = sorted((ROOT / 'gates/shadow-policy' / folder).glob('*.png'))
    assert len(paths) == count
    for path in paths:
        meta = read(path.with_suffix('.json'))
        assert meta['cameraFOV'] == 90 and not meta['labeledActors'] and meta['grid']['spacingCm'] == 0
        with Image.open(path) as im:
            assert im.size == (2038, 788)
        images.append({'file': path.relative_to(ROOT).as_posix(), 'sha256': sha(path)})
for name in ['boarding-close', 'aerial']:
    shutil.copyfile(ROOT / 'gates/shadow-policy/final' / (name + '.png'), OUT / (name + '.png'))
write(OUT / 'preservation.json', dict(result='SAVED_AND_FRESH_VERIFIED', actors=335,
    unchanged_packages=1251, new_native_assets=0,
    map_sha256=packages['SeaplaneVR/Maps/L_IslandJourney_V1.umap'],
    config_sha256=sha(config), config_line='r.Shadow.LODDistanceFactor.CascadeScale=1',
    unrelated_preserved=protected, exits=exits, images=images, visual_cycle='1/3',
    AAA_accepted=False, PSVR2_native90_accepted=False))
files = []
for folder in ['gates/shadow-attribution', 'gates/shadow-policy']:
    files += list((ROOT / folder).rglob('*'))
for name in RUNS:
    files += list((ROOT / 'gates/mcp' / name).rglob('*'))
for name in RUNS[1:6]:
    files += list(csv_folder.glob(name + '-*.csv'))
files += [ROOT / builder, config, OUT / 'DECISIONS.md']
files += [ROOT / 'scripts/game' / name for name in ['shadow_attribution.py',
    'shadow_attribution.json', 'shadow_cost_runner.py', 'analyze_shadow_attribution.py',
    'shadow_policy_review.py', 'shadow_policy.json', 'archive_shadow_policy.py',
    'capture_environment_views.ps1']]
files = sorted({p for p in files if p.is_file()})
helpers = {sha(p) for p in files if p.suffix == '.py'}
assert all(row['helper_sha256'] in helpers for row in receipts.values())
items = {p.relative_to(ROOT).as_posix(): {'bytes': p.stat().st_size, 'sha256': sha(p)} for p in files}
with zipfile.ZipFile(OUT / 'evidence.zip', 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
    for p in files:
        archive.write(p, p.relative_to(ROOT).as_posix())
with zipfile.ZipFile(OUT / 'evidence.zip') as archive:
    for name, row in items.items():
        data = archive.read(name)
        assert len(data) == row['bytes'] and hashlib.sha256(data).hexdigest() == row['sha256']
write(OUT / 'index.json', dict(files=items, evidence_zip_sha256=sha(OUT / 'evidence.zip')))
print(json.dumps(dict(payloads=len(items), bytes=sum(x['bytes'] for x in items.values()), reviewed_images=len(images))))
