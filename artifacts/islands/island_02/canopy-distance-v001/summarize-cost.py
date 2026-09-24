from pathlib import Path
import csv,json,statistics,hashlib,shutil,sys
H=Path(__file__).parent;R=H.parents[3];run=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/(sys.argv[1] if len(sys.argv)>1 else 'aaa137-overhead-timing-1')
r=json.loads((run/'result.json').read_text());assert r['result']=='CANOPY_DISTANCE_TIMING_RESTORED' and not r['restore_errors'];rows=[]
for p in r['phases']:
 file=Path(p['csv']);raw=list(csv.reader(file.open()));assert raw[-1][:2]==['[HasHeaderRowAtEnd]','1'];header=raw[-2];data=[dict(zip(header,q)) for q in raw[1:-2]];assert len(data)==600
 metrics={}
 for key in ('FrameTime','GameThreadTime','RenderThreadTime','GPUTime','GPU/Translucency','GPU/Basepass','GPU/ShadowDepths','GPU/Prepass','RHI/PrimitivesDrawn','RHI/DrawCalls','GPUMem/LocalUsedMB'):
  values=sorted(float(q[key]) for q in data);assert all(v>=0 for v in values);metrics[key]=dict(median=statistics.median(values),p95=values[int(.95*(len(values)-1))])
 assert metrics['GPUTime']['median']>0
 dest=H/file.name;shutil.copyfile(file,dest)
 rows.append(dict(phase=p['selected'],frames=len(data),camera=p['camera'],csv=dest.name,sha256=hashlib.sha256(dest.read_bytes()).hexdigest(),metrics=metrics))
a=statistics.mean(x['metrics']['GPUTime']['median'] for x in rows if x['phase']=='Original');b=statistics.mean(x['metrics']['GPUTime']['median'] for x in rows if x['phase']=='Candidate')
result=dict(result='CANOPY_DISTANCE_MONO_COMPARISON_RECORDED',phase_order=[x['phase'] for x in rows],phases=rows,original_median_mean_ms=a,candidate_median_mean_ms=b,relative_percent=(b/a-1)*100,baseline_drift_percent=abs(rows[0]['metrics']['GPUTime']['median']-rows[2]['metrics']['GPUTime']['median'])/statistics.mean(rows[i]['metrics']['GPUTime']['median'] for i in (0,2))*100,scope='Single lagoon overhead camera, three600frame phases, editor viewport and host conditions only. Camera checked at each phase start; CSV has no View channel. No concurrent screenshots during measurement. Not headset/native90Hz or whole-scene budget acceptance.')
(H/('cost-summary-fresh.json' if len(sys.argv)>1 else 'cost-summary.json')).write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='phases'},indent=2))
