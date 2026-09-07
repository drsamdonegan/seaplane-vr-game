"""Archive measured substrate cost and restored native camera diagnosis."""
from pathlib import Path
import gzip
import hashlib
import json
import math
import shutil
import subprocess
import zipfile
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT/'gates/shore-cost-motion'
OUT = ROOT/'docs/audits/2026-09-08-shore-cost'


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def write(path, value):
    path.write_text(json.dumps(value, indent=2)+'\n', encoding='utf-8')


assert not (OUT/'evidence.zip').exists(), 'Preserve completed evidence'
exit_record = read(WORK/'editor-1/exit.json')
assert exit_record['process_absent'] and exit_record['normal_exit']
runs = ['shore-cost-inspect-1', 'shore-cost-pier-1', 'shore-cost-boarding-1', 'shore-motion-1', 'shore-motion-2']
receipts = {name: read(ROOT/'gates/mcp'/name/'result.json') for name in runs}
for name in runs[1:]:
    receipt = receipts[name]
    assert not receipt['restore_errors'] and not receipt['dirty_after']
    assert receipt['restored_camera'] == receipt['original_camera']
    before = json.loads(gzip.decompress((ROOT/'gates/mcp'/name/'world-before.json.gz').read_bytes()))
    after = json.loads(gzip.decompress((ROOT/'gates/mcp'/name/'world-after.json.gz').read_bytes()))
    assert before == after and len(after['actors']) == 335
    assert receipt['result'] == ('FAIL' if name == 'shore-motion-1' else 'SHORE_DIAGNOSTIC_PASS')
content = ROOT/'unreal/SeaplaneVR/Content'
packages = {p.relative_to(content).as_posix(): sha(p) for p in content.rglob('*') if p.suffix in ['.umap', '.uasset']}
assert packages == receipts['shore-cost-inspect-1']['packages'] and len(packages) == 1251
protected = read(ROOT/'docs/audits/2026-09-07-shore-rocks/unrelated-preserved.json')
assert all(sha(ROOT/name) == value for name,value in protected.items())
builder = 'unreal/SeaplaneVR/Content/Python/seaplane_toolset/builders.py'
assert (ROOT/builder).read_bytes().startswith(subprocess.check_output(['git', 'show', '401d09a5:'+builder], cwd=ROOT))
motion = ROOT/'gates/mcp/shore-motion-2'
frames = read(motion/'capture-times.json')
profile = read(ROOT/'scripts/game/shore_cost_motion.json')
first, last = [profile['views'][name]['location_cm'] for name in ['pier', 'boarding']]
axis = [b-a for a,b in zip(first,last)]
length2 = sum(x*x for x in axis)
fractions = []
inventory = []
for row in frames:
    name = row['name']
    meta = read(motion/(name+'.json'))
    point = [meta['cameraLocation'][k] for k in ['x', 'y', 'z']]
    requested = [row['requested_camera']['location'][k] for k in ['x', 'y', 'z']]
    assert math.dist(point, requested) < 1e-5 and meta['cameraFOV'] == 90
    assert not meta['labeledActors'] and meta['grid']['spacingCm'] == 0
    fraction = sum((x-a)*b for x,a,b in zip(point,first,axis))/length2
    fractions.append(fraction)
    with Image.open(motion/(name+'.png')) as im:
        assert im.size == (2038, 788)
    inventory.append(dict(name=name, path_fraction=fraction, png_sha256=sha(motion/(name+'.png')), host_request_seconds=row['request_host_seconds']))
assert len(frames) == 53 and fractions[0] < .02 and fractions[-1] > .99
assert all(b >= a for a,b in zip(fractions,fractions[1:]))
native = receipts['shore-motion-2']
write(OUT/'motion.json', dict(result='CAMERA_SEQUENCE_RESTORED', frames=inventory, native_camera_samples=len(native['samples']),
    engine_frame_span=native['samples'][-1]['engine_frame']-native['samples'][0]['engine_frame'],
    capture_rate_hz=(len(frames)-1)/(frames[-1]['request_host_seconds']-frames[0]['request_host_seconds']),
    limits='Sparse monoscopic snapshots; no continuous temporal, selected LOD, motion comfort, collision or stereo acceptance.', excluded_run='shore-motion-1'))
shutil.copyfile(WORK/'performance.json', OUT/'performance.json')
for source, name in [('native-000', 'pier'), ('native-020', 'shore-mid'), ('native-052', 'boarding')]:
    shutil.copyfile(motion/(source+'.png'), OUT/(name+'.png'))
write(OUT/'preservation.json', dict(result='DIAGNOSTICS_RESTORED', actors=335, unchanged_packages=1251,
    map_sha256=packages['SeaplaneVR/Maps/L_IslandJourney_V1.umap'], unrelated_preserved=protected,
    editor_pid=exit_record['pid'], editor_closed_normally=True, new_native_assets=0, visual_cycles_consumed=0,
    AAA_accepted=False, PSVR2_native90_accepted=False))
files = list(WORK.rglob('*'))
for name in runs:
    files += list((ROOT/'gates/mcp'/name).rglob('*'))
files += list((ROOT/'unreal/SeaplaneVR/Saved/Profiling/CSV').glob('shore-cost-*-1-*.csv'))
files += [ROOT/builder, OUT/'DECISIONS.md']
files += [ROOT/'scripts/game'/name for name in ['shore_cost_motion.py', 'shore_cost_motion.json', 'capture_shore_motion.ps1', 'analyze_shore_cost.py', 'archive_shore_cost.py']]
files = sorted({p for p in files if p.is_file()})
helpers = {sha(p) for p in files if p.suffix == '.py'}
assert all(row['helper_sha256'] in helpers for row in receipts.values())
items = {p.relative_to(ROOT).as_posix(): dict(bytes=p.stat().st_size, sha256=sha(p)) for p in files}
with zipfile.ZipFile(OUT/'evidence.zip', 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
    for p in files:
        archive.write(p, p.relative_to(ROOT).as_posix())
with zipfile.ZipFile(OUT/'evidence.zip') as archive:
    for name,row in items.items():
        data = archive.read(name)
        assert len(data) == row['bytes'] and hashlib.sha256(data).hexdigest() == row['sha256']
write(OUT/'index.json', dict(files=items, evidence_zip_sha256=sha(OUT/'evidence.zip')))
print(json.dumps(dict(payloads=len(items), bytes=sum(x['bytes'] for x in items.values()), motion_frames=len(frames))))
