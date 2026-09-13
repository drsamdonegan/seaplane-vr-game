"""Analyze balanced original-versus-crown CSV samples without inferring VR cost."""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import math
import statistics

ROOT = Path(__file__).resolve().parents[2]


def main(run_id):
    out = Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id
    receipt = json.loads((out/'result.json').read_text())
    assert receipt['mode'] in ('COST_CLOSE','COST_AERIAL')
    assert receipt['result'] == 'TREE_RUNTIME_RESTORED' and not receipt['restore_errors']
    assert len(receipt['stages']) == 6 and receipt['capture_frames'] == 240
    assert receipt['visible_plants'] == 822 and receipt['hidden_neighbour_groups'] == 0
    required = ['GPUTime','GPU/Basepass','GPU/ShadowDepths','GPU/Prepass',
                'GPU/PostProcessing','GPU/SlateUI','RHI/DrawCalls','GPUMem/LocalUsedMB']
    optional = ['FrameTime','GameThreadTime','RenderThreadTime','RHIThreadTime']
    profiles = []
    for stage in receipt['stages']:
        file = ROOT/'unreal/SeaplaneVR/Saved/Profiling/CSV'/stage['file']
        with file.open(encoding='utf-8-sig',newline='') as stream:
            rows = list(csv.reader(stream))
        meta = dict(zip(rows[-1][::2],rows[-1][1::2]))
        header = rows[-2]
        assert meta['[HasHeaderRowAtEnd]'] == '1' and header[:len(rows[0])] == rows[0]
        assert len(rows[1:-2]) == 240
        raw = rows[6:-7]
        assert len(raw) == 230
        stats = {}
        for key in required+[k for k in optional if k in header]:
            assert header.count(key) == 1
            index = header.index(key)
            values = [float(v[index] or 0) for v in raw]
            assert all(math.isfinite(v) and v>=0 for v in values)
            stats[key] = dict(median=statistics.median(values),p95=sorted(values)[math.ceil(.95*len(values))-1],
                              min=min(values),max=max(values))
        assert stats['GPUTime']['min'] > 0
        profiles.append(dict(**stage,sha256=hashlib.sha256(file.read_bytes()).hexdigest(),metadata=meta,
                             raw_frames=240,kept_frames=230,stats=stats,
                             unavailable_cpu_metrics=[k for k in optional if k not in header]))
    pairs = []
    for i in (0,2,4):
        pair = {v['condition']:v for v in profiles[i:i+2]}
        assert set(pair) == {'candidate','baseline'}
        pairs.append({k:pair['candidate']['stats'][k]['median']-pair['baseline']['stats'][k]['median']
                      for k in required})
    result = dict(scope=receipt['scope'],comparison=receipt['comparison'],view=receipt['mode'],
                  changed_instances=12,unchanged_instances=810,profiles=profiles,
                  candidate_minus_baseline=pairs,
                  candidate_gpu_medians_ms=[v['stats']['GPUTime']['median'] for v in profiles if v['condition']=='candidate'])
    destination = out/'performance.json'
    assert not destination.exists()
    destination.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='profiles'},indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--run',required=True)
    main(parser.parse_args().run)
