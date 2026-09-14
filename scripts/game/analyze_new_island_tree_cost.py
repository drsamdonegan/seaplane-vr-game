"""Analyze balanced original-versus-crown CSV samples without inferring VR cost."""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import math
import statistics

ROOT = Path(__file__).resolve().parents[2]


def main(run_id,validate_only=False):
    out = Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id
    receipt = json.loads((out/'result.json').read_text())
    assert receipt['mode'] in ('COST_CLOSE','COST_AERIAL')
    reload = json.loads((out/'reload.json').read_text())
    assert reload['result']=='TREE_RUNTIME_RELOAD_VERIFIED' and not reload['dirty_after']
    assert reload['source_receipt_sha256']==hashlib.sha256((out/'result.json').read_bytes()).hexdigest()
    assert not receipt['error']
    assert (receipt['result']=='TREE_RUNTIME_RESTORED_PENDING_RELOAD' and not receipt['restore_errors']) or reload['known_initial_dirty_failure']
    assert receipt['hism_control_policy']=='refreshed-native-bounds-and-face-box-queries-v1'
    assert receipt['changed_instances']==12
    def bounds(rows):
        assert len(rows)==1 and rows[0]['instances']==12
        row=rows[0]
        assert row['maximum_pose_error']<=1e-10 and row['maximum_bounds_error_cm']<=.1
        queries=row['spatial_queries']
        assert len(queries)==72
        assert {(q['instance'],q['axis'],q['side']) for q in queries}=={(i,a,s) for i in range(12) for a in range(3) for s in (0,1)}
        assert all(q['actual']==q['expected'] and q['instance'] in q['actual'] for q in queries)
    native=json.loads((out/'native-config.json').read_text(encoding='utf-8-sig'))
    candidates={native['native_directory']+'/'+v['replacement']+'.'+v['replacement'] for v in
        json.loads((out.parent/json.loads((out/'review-config.json').read_text())['inspection_run']/'groups.json').read_text())}
    assert len(candidates)==1
    for rows in [receipt['initial_bounds'],receipt['restored_bounds'],reload['memory']['bounds'],reload['saved']['bounds']]:
        bounds(rows)
        assert rows[0]['mesh']==native['expected_current_mesh']
    for stage in receipt['stages']:
        bounds(stage['bounds'])
        assert stage['bounds'][0]['mesh']==(next(iter(candidates)) if stage['condition']=='candidate' else native['runtime_baseline']['mesh'])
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
                  bounds_qualified=True,reload_receipt_sha256=hashlib.sha256((out/'reload.json').read_bytes()).hexdigest(),
                  changed_instances=12,unchanged_instances=810,profiles=profiles,
                  candidate_minus_baseline=pairs,
                  candidate_gpu_medians_ms=[v['stats']['GPUTime']['median'] for v in profiles if v['condition']=='candidate'])
    destination = out/'performance.json'
    if not validate_only:
        assert not destination.exists()
        destination.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='profiles'},indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--run',required=True)
    parser.add_argument('--validate-only',action='store_true')
    args=parser.parse_args()
    main(args.run,args.validate_only)
