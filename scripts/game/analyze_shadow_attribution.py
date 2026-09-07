"""Summarize the defined native CSV comparisons, without a headset budget claim."""
from pathlib import Path
import csv
import hashlib
import json
import math
import statistics

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT/'gates/shadow-attribution'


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
    assert len(raw) == 480 and float(metadata['[captureduration]']) > 0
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


import argparse
parser = argparse.ArgumentParser()
parser.add_argument('run_id', choices=['shadow-forest-cost-3','shadow-pines-cost-1','shadow-scans-cost-1','shadow-cascade-cost-1'])
args = parser.parse_args()
receipt = read(ROOT/'gates/mcp'/args.run_id/'result.json')
assert receipt['result'] == 'SHADOW_DIAGNOSTIC_PASS' and not receipt['restore_errors'] and not receipt['dirty_after']
assert receipt['capture_frames'] == 480 and len(receipt['stages']) == 6
is_policy = 'cvar_control' in receipt
field = 'policy' if is_policy else 'shadows'
positive, negative = ('baseline','candidate') if is_policy else ('enabled','disabled')
profiles = [dict(**{field:stage[field]}, **sample(ROOT/'unreal/SeaplaneVR/Saved/Profiling/CSV'/stage['file'])) for stage in receipt['stages']]
pairs = []
for i in [0,2,4]:
    pair = {x[field]:x for x in profiles[i:i+2]}
    assert set(pair) == {positive,negative}
    pairs.append({k:pair[positive]['stats'][k]['median']-pair[negative]['stats'][k]['median'] for k in ['GPUTime','GPU/ShadowDepths','GPU/Basepass','GPU/Prepass','GPU/PostProcessing','GPU/SlateUI']})
summary = dict(scope='Monoscopic D3D11 SM5 WindowsEditor, fixed boarding camera, 480 native frames per stage, 3 paired reversible controls. No stereo/native90 acceptance.', group=receipt['group'],components=receipt['components'],profiles=profiles)
summary[('baseline_minus_candidate' if is_policy else 'shadow_enabled_minus_disabled')+'_median_differences_ms']=pairs
out=WORK/(args.run_id+'-performance.json')
assert not out.exists(),'Preserve previous analysis'
out.write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
print(json.dumps(dict(group=receipt['group'],pairs=pairs,**{positive+'_gpu_medians':[x['stats']['GPUTime']['median'] for x in profiles if x[field]==positive],negative+'_gpu_medians':[x['stats']['GPUTime']['median'] for x in profiles if x[field]==negative]}),indent=2))
