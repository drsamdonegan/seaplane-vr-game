"""Archive the saved, unassigned native pine checkpoint after clean editor exits."""
from pathlib import Path
import hashlib
import json
import shutil
import zipfile

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / 'gates/pine-material-native'
OUT = ROOT / 'docs/audits/2026-09-08-pine-material-native'
CONTENT = ROOT / 'unreal/SeaplaneVR/Content'
HELPERS = ['pine_material_assets.py', 'pine_material_preparation.py',
           'build_pine_parity_materials.py', 'verify_pine_material_native.py',
           'test_pine_material_native_verifier.py', 'archive_pine_material_native.py']


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def write(path, data):
    path.write_text(json.dumps(data, indent=2), encoding='utf-8')


assert not (OUT / 'evidence.zip').exists(), 'Preserve completed archives'
profile = read(ROOT / 'scripts/game/pine_material_parity.json')
assert not profile['native_material_builder_enabled']
assert not profile['native_asset_preparation_enabled']
assert not profile['native_production_rollout_authorized_by_this_profile']
source = ROOT / profile['source_directory']
manifest = read(source / 'manifest.json')
assert all(sha(source / name) == value for name, value in manifest['files'].items())
assert read(WORK / 'verifier-controls.json')['result'] == 'PINE_VERIFIER_FBX_CONTROLS_PASS'
correspondence = read(WORK / 'native-1/native-correspondence.json')
assert correspondence['result'] == 'PINE_PUBLIC_NATIVE_CORRESPONDENCE_PASS'
assert sorted(row['lod'] for row in correspondence['lods']) == [0, 1, 2, 3]
mesh_file = CONTENT / profile['destination'].removeprefix('/Game/') / (profile['asset_name'] + '.uasset')
for row in correspondence['lods']:
    import gzip
    payload_path = ROOT / row['file']
    assert sha(payload_path) == row['sha256']
    payload = json.loads(gzip.decompress(payload_path.read_bytes()))
    assert payload['mesh_package_sha256'] == sha(mesh_file)

initial = read(ROOT / 'gates/mcp/pine-material-native-audit-1/result.json')
fresh_paths = ['pine-material-native-fresh-audit-2', 'pine-material-native-fresh-audit-3']
fact_keys = ['mask', 'materials', 'mesh', 'referencers']
for run in fresh_paths:
    result = read(ROOT / 'gates/mcp' / run / 'result.json')
    assert result['result'] == 'PINE_NATIVE_AUDIT_PASS'
    assert result['actors'] == 333 and result['dirty_before'] == result['dirty_after'] == []
    assert all(result[key] == initial[key] for key in fact_keys)
    assert not result['mutation_started'] and not result['production_rollout']
assert read(ROOT / 'gates/mcp/pine-material-native-fresh-audit-1/result.json')['result'] == 'FAIL'
for session in ['native-1', 'fresh-1', 'fresh-2']:
    assert read(WORK / session / 'editor-exit.json')['process_absent']

before = read(WORK / 'native-1/content-before.json')
saved = read(WORK / 'native-1/content-after.json')
after = {p.relative_to(CONTENT).as_posix(): sha(p) for p in CONTENT.rglob('*')
         if p.is_file() and p.suffix in ['.uasset', '.umap']}
assert len(before) == 1205 and len(after) == 1211 and after == saved
assert all(after.get(name) == value for name, value in before.items())
new = {name: value for name, value in after.items() if name not in before}
assert len(new) == 6 and all(name.startswith(profile['destination'].removeprefix('/Game/') + '/') for name in new)
unrelated = read(ROOT / 'docs/audits/2026-09-07-shore-rocks/unrelated-preserved.json')
assert all(sha(ROOT / name) == value for name, value in unrelated.items())
write(WORK / 'fresh-2/content-after.json', after)
write(WORK / 'preservation.json', {
    'result': 'PINE_NATIVE_FRESH_PERSISTENCE_AND_PRESERVATION_PASS',
    'packages': len(after), 'original_packages_unchanged': len(before),
    'new_packages': new, 'unrelated_preserved': unrelated,
    'map_sha256': after['SeaplaneVR/Maps/L_IslandJourney_V1.umap'],
    'fresh_fact_keys_equal': fact_keys, 'actors': 333,
    'production_rollout': False, 'AAA_accepted': False,
})
for name in HELPERS:
    path = ROOT / 'scripts/game' / name
    compile(path.read_text(encoding='utf-8-sig'), str(path), 'exec')
builder = ROOT / 'unreal/SeaplaneVR/Content/Python/seaplane_toolset/builders.py'
compile(builder.read_text(encoding='utf-8-sig'), str(builder), 'exec')

native_dirs = sorted((ROOT / 'gates/mcp').glob('pine-material-native-*'))
paths = [p for directory in [WORK, *native_dirs] for p in directory.rglob('*') if p.is_file()]
paths += [ROOT / 'scripts/game' / name for name in HELPERS + ['pine_material_parity.json']]
paths += [builder, source / 'manifest.json',
          ROOT / 'gates/mcp/ef3-transition-fresh-restored-1/world-after.json.gz']
paths = sorted(set(paths))
OUT.mkdir(parents=True, exist_ok=True)
archive = OUT / 'evidence.zip'
index = []
with zipfile.ZipFile(archive, 'x', zipfile.ZIP_DEFLATED, compresslevel=6) as stream:
    for path in paths:
        name = path.relative_to(ROOT).as_posix()
        stream.write(path, name)
        index.append({'path': name, 'bytes': path.stat().st_size, 'sha256': sha(path)})
with zipfile.ZipFile(archive) as stream:
    assert stream.testzip() is None
    assert all(hashlib.sha256(stream.read(row['path'])).hexdigest() == row['sha256'] for row in index)
for name in ['pine-prepared.png', 'pine-old-rejected.png', 'pine-prepared-editor.png', 'pine-old-editor.png']:
    shutil.copy2(WORK / 'native-1' / name, OUT / name)
shutil.copy2(WORK / 'preservation.json', OUT / 'preservation.json')
shutil.copy2(WORK / 'native-1/native-correspondence.json', OUT / 'native-correspondence.json')
write(OUT / 'index.json', {'result': 'PINE_NATIVE_CHECKPOINT_ARCHIVED', 'files': index,
                         'zip_sha256': sha(archive), 'production_rollout': False, 'AAA_accepted': False})
print(json.dumps({'result': 'PINE_NATIVE_ARCHIVE_PASS', 'files': len(index),
                  'zip_bytes': archive.stat().st_size, 'packages': len(after)}))
