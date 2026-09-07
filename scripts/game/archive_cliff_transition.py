"""Archive the completed, rejected EF3 transition review and verify restored packages."""
from pathlib import Path
import hashlib
import json
import shutil
import zipfile

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'docs/audits/2026-09-07-cliff-transition'
WORK = ROOT / 'gates/cliff-transition'
CONTENT = ROOT / 'unreal/SeaplaneVR/Content'

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def write(path, value):
    path.write_text(json.dumps(value, indent=2), encoding='utf-8')

before = read(WORK / 'native-1/content-restored.json')
after = {p.relative_to(CONTENT).as_posix(): sha(p) for p in CONTENT.rglob('*') if p.is_file() and p.suffix in ['.uasset', '.umap']}
assert before == after and len(after) == 1205
unrelated = read(ROOT / 'docs/audits/2026-09-07-shore-rocks/unrelated-preserved.json')
assert all(sha(ROOT / name) == value for name, value in unrelated.items())
assert read(ROOT / 'gates/mcp/ef3-transition-fresh-restored-1/result.json')['result'] == 'CLIFF_TRANSITION_RESTORED_AUDIT_PASS'
assert read(WORK / 'fresh-1/editor-exit.json')['exited']
write(WORK / 'fresh-1/preservation.json', {'result': 'FRESH_RESTORED_CONTENT_AND_UNRELATED_PASS', 'content_packages': len(after), 'all_saved_package_bytes_unchanged': True, 'map_sha256': after['SeaplaneVR/Maps/L_IslandJourney_V1.umap'], 'unrelated_preserved': unrelated})
OUT.mkdir(parents=True, exist_ok=True)
paths = list(p for p in WORK.rglob('*') if p.is_file())
for directory in sorted((ROOT / 'gates/mcp').glob('ef3-transition-*')):
    paths.extend(p for p in directory.rglob('*') if p.is_file())
paths.extend(ROOT / 'scripts/game' / name for name in ['author_cliff_transition.py', 'finish_cliff_transition_roles.py', 'compare_cliff_transition.py', 'environment_cliff_transition.py', 'cliff_transition_native_ops.py', 'environment_cliff_transition.json', 'verify_cliff_transition_source.py', 'archive_cliff_transition.py'])
paths.append(ROOT / 'unreal/SeaplaneVR/Content/Python/seaplane_toolset/builders.py')
paths = sorted(set(paths))
archive = OUT / 'evidence.zip'
assert not archive.exists(), 'Preserve prior archive'
index = []
with zipfile.ZipFile(archive, 'x', zipfile.ZIP_DEFLATED, compresslevel=6) as stream:
    for path in paths:
        name = path.relative_to(ROOT).as_posix()
        stream.write(path, name)
        index.append({'path': name, 'bytes': path.stat().st_size, 'sha256': sha(path)})
with zipfile.ZipFile(archive) as stream:
    assert stream.testzip() is None
    for row in index:
        assert hashlib.sha256(stream.read(row['path'])).hexdigest() == row['sha256']
for phase in ['before', 'after']:
    target = OUT / 'native-1' / phase
    target.mkdir(parents=True, exist_ok=True)
    for path in (WORK / 'native-1' / phase).glob('*.png'):
        shutil.copy2(path, target / path.name)
for path in WORK.glob('*.png'):
    shutil.copy2(path, OUT / path.name)
write(OUT / 'index.json', {'result': 'REJECTED_EF3_CYCLE_3_ARCHIVED', 'AAA_accepted': False, 'zip_sha256': sha(archive), 'files': index})
print(json.dumps({'result': 'CLIFF_TRANSITION_ARCHIVE_PASS', 'files': len(index), 'zip_bytes': archive.stat().st_size, 'packages': len(after)}))
