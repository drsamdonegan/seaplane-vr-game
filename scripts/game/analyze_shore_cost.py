"""Summarize the defined native CSV comparisons, without a headset budget claim."""
from pathlib import Path
import csv
import hashlib
import json
import math
import statistics

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT/'gates/shore-cost-motion'


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def percentile(values, q):
    values = sorted(values)
    at = (len(values)-1)*q
    low = math.floor(at)
    high = math.ceil(at)
    return values[low]+(values[high]-values[low])*(at-low)


def sample(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        rows = list(csv.reader(stream))
    metadata = dict(zip(rows[-1][::2], rows[-1][1::2]))
    assert metadata['[HasHeaderRowAtEnd]'] == '1'
    header = rows[-2]
    assert header[:len(rows[0])] == rows[0]
    duplicates = sorted({name for name in header if header.count(name) > 1})
    raw = rows[1:-2]
    assert len(raw) > 50 and 5.5 < float(metadata['[captureduration]']) < 6.5
    kept = raw[5:-5]
    stats = {}
    for key in ['FrameTime', 'GPUTime', 'GPU/Basepass', 'GPU/ShadowDepths', 'GPU/Prepass', 'GPU/PostProcessing', 'GPU/SlateUI', 'RHI/DrawCalls', 'GPUMem/LocalUsedMB']:
        assert header.count(key) == 1, 'Ambiguous measured column: '+key
        index = header.index(key)
        assert all(len(row) > index for row in kept)
        values = [float(row[index] or 0) for row in kept]
        assert all(math.isfinite(x) and x >= 0 for x in values)
        stats[key] = dict(median=statistics.median(values), p95=percentile(values, .95), min=min(values), max=max(values))
    assert stats['GPUTime']['min'] > 0
    return dict(file=path.name, sha256=sha(path), metadata=metadata, raw_frames=len(raw), kept_frames=len(kept), discard_first_and_last=5, unreported_duplicate_columns=duplicates, stats=stats)


summary = dict(scope='D3D11 SM5 monoscopic WindowsEditor. Two held views, 3 paired comparisons per view. No play/physics/stereo/native90 acceptance.', screen_percentage=100, views={})
for view in ['pier', 'boarding']:
    run = 'shore-cost-'+view+'-1'
    receipt = read(ROOT/'gates/mcp'/run/'result.json')
    assert receipt['result'] == 'SHORE_DIAGNOSTIC_PASS' and not receipt['restore_errors'] and not receipt['dirty_after']
    assert len(receipt['stages']) == 6 and receipt['restored_camera'] == receipt['original_camera']
    profiles = [dict(material=stage['material'], **sample(ROOT/'unreal/SeaplaneVR/Saved/Profiling/CSV'/stage['file'])) for stage in receipt['stages']]
    pairs = []
    for i in [0, 2, 4]:
        pair = {x['material']: x for x in profiles[i:i+2]}
        assert set(pair) == {'corrected', 'previous'}
        pairs.append({key: pair['corrected']['stats'][key]['median']-pair['previous']['stats'][key]['median'] for key in ['GPUTime', 'GPU/Basepass', 'GPU/Prepass', 'GPU/ShadowDepths', 'GPU/PostProcessing', 'GPU/SlateUI']})
    summary['views'][view] = dict(profiles=profiles, corrected_minus_previous_median_differences_ms=pairs,
        corrected_gpu_medians_ms=[x['stats']['GPUTime']['median'] for x in profiles if x['material'] == 'corrected'],
        previous_gpu_medians_ms=[x['stats']['GPUTime']['median'] for x in profiles if x['material'] == 'previous'])
output = WORK/'performance.json'
assert not output.exists(), 'Preserve previous analysis'
output.write_text(json.dumps(summary, indent=2)+'\n', encoding='utf-8')
print(json.dumps({view: {k: value for k,value in row.items() if k != 'profiles'} for view,row in summary['views'].items()}, indent=2))
