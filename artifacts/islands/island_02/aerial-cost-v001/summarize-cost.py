"""Read completed 600-frame CSVs and compare each hidden group to its bracketing baselines."""
from pathlib import Path
import csv,json,statistics,hashlib,shutil,sys
H=Path(__file__).parent;run=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/sys.argv[1]
r=json.loads((run/'result.json').read_text());partial=len(sys.argv)>2 and sys.argv[2]=='--completed-prefix'
assert not r['restore_errors']
if partial:
 assert r['result']=='FAIL' and r['error']=='300second watchdog'
 phases=[p for p in r['phases'] if 'csv' in p]
 while phases and phases[-1]['hidden_group']!='baseline':phases.pop()
 assert len(phases)>=3
else:
 assert r['result']=='AERIAL_COST_TIMING_RESTORED';phases=r['phases']
rows=[]
for p in phases:
 file=Path(p['csv']);raw=list(csv.reader(file.open()));assert raw[-1][:2]==['[HasHeaderRowAtEnd]','1'];header=raw[-2];data=[dict(zip(header,q)) for q in raw[1:-2]];assert len(data)==600
 assert p['camera']==p['end_camera']==r['camera']
 metrics={}
 for key in ('FrameTime','GameThreadTime','RenderThreadTime','GPUTime','GPU/Translucency','GPU/Basepass','GPU/ShadowDepths','GPU/ShadowProjection','RHI/DrawCalls','GPUMem/LocalUsedMB'):
  values=sorted(float(q[key]) for q in data);assert all(v>=0 for v in values);metrics[key]=dict(median=statistics.median(values),p95=values[int(.95*(len(values)-1))])
 assert metrics['GPUTime']['median']>0
 dest=H/file.name;shutil.copyfile(file,dest)
 rows.append(dict(hidden_group=p['hidden_group'],frames=len(data),camera=p['camera'],csv=dest.name,sha256=hashlib.sha256(dest.read_bytes()).hexdigest(),metrics=metrics))
comparisons=[]
for i in range(1,len(rows),2):
 before,variant,after=rows[i-1:i+2];assert before['hidden_group']==after['hidden_group']=='baseline'
 baseline={k:statistics.mean([before['metrics'][k]['median'],after['metrics'][k]['median']]) for k in variant['metrics']}
 deltas={k:baseline[k]-variant['metrics'][k]['median'] for k in baseline}
 comparisons.append(dict(hidden_group=variant['hidden_group'],baseline_median_ms=baseline['GPUTime'],hidden_median_ms=variant['metrics']['GPUTime']['median'],reduction_ms=deltas['GPUTime'],reduction_percent=100*deltas['GPUTime']/baseline['GPUTime'],bracket_drift_percent=100*abs(before['metrics']['GPUTime']['median']-after['metrics']['GPUTime']['median'])/baseline['GPUTime'],metric_reductions=deltas))
result=dict(result='PARTIAL_DIAGNOSTIC_PAIRS_RECORDED' if partial else 'AERIAL_GROUP_DIAGNOSTIC_COST_RECORDED',run=run.name,original_run_result=r['result'],original_run_error=r['error'],excluded_unbracketed_or_partial_phases=len(r['phases'])-len(phases),phases=rows,comparisons=comparisons,scope=r['scope'],restoration_verified=True,production_accepted=False,whole_goal_accepted=False)
(H/(run.name+'-summary.json')).write_text(json.dumps(result,indent=2)+'\n');shutil.copyfile(run/'result.json',H/(run.name+'-complete.json'));print(json.dumps(comparisons,indent=2))
