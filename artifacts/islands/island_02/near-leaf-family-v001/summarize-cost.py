"""Preserve completed pilot CSVs and compare to the two surrounding baselines."""
from pathlib import Path
import csv, hashlib, json, statistics, shutil
H=Path(__file__).parent
run=H/'aaa188-runtime-timing-pilot'
r=json.loads((run/'result.json').read_text())
assert r['result']=='NEAR_LEAF_FAMILY_TIMING_RESTORED' and not r['restore_errors'] and not r['error']
rows=[]
for phase in r['phases']:
    file=Path(phase['csv']); raw=list(csv.reader(file.open()))
    assert raw[-1][:2]==['[HasHeaderRowAtEnd]','1']
    header=raw[-2]; data=[dict(zip(header,q)) for q in raw[1:-2]]
    assert len(data)==600 and phase['camera']==phase['end_camera']==r['camera']
    metrics={}
    for key in ('FrameTime','GameThreadTime','RenderThreadTime','GPUTime','GPU/Translucency','GPU/Basepass','GPU/ShadowDepths','GPU/ShadowProjection','RHI/DrawCalls','RHI/PrimitivesDrawn','GPUMem/LocalUsedMB'):
        if key not in header: continue
        values=sorted(float(q[key]) for q in data)
        assert all(v>=0 for v in values)
        metrics[key]=dict(median=statistics.median(values),p95=values[int(.95*(len(values)-1))])
    assert metrics['GPUTime']['median']>0
    dest=H/file.name; shutil.copyfile(file,dest)
    rows.append(dict(selection=phase['hidden_group'],frames=len(data),camera=phase['camera'],csv=dest.name,sha256=hashlib.sha256(dest.read_bytes()).hexdigest(),metrics=metrics))
assert [x['selection'] for x in rows]==['baseline','pilot','baseline']
before,candidate,after=rows
baseline={key:statistics.mean([before['metrics'][key]['median'],after['metrics'][key]['median']]) for key in candidate['metrics']}
deltas={key:baseline[key]-candidate['metrics'][key]['median'] for key in baseline}
comparison=dict(baseline_median_ms=baseline['GPUTime'],candidate_median_ms=candidate['metrics']['GPUTime']['median'],reduction_ms=deltas['GPUTime'],reduction_percent=100*deltas['GPUTime']/baseline['GPUTime'],bracket_drift_percent=100*abs(before['metrics']['GPUTime']['median']-after['metrics']['GPUTime']['median'])/baseline['GPUTime'],metric_reductions=deltas)
result=dict(result='NEAR_LEAF_FAMILY_PILOT_COST_RECORDED',phases=rows,comparison=comparison,scope=r['scope'],restoration_verified=True,production_accepted=False,whole_goal_accepted=False)
(H/'timing-summary.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(comparison,indent=2))
