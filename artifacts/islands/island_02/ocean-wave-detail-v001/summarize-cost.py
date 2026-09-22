from pathlib import Path
import csv,json,statistics,hashlib,shutil
H=Path(__file__).parent;R=H.parents[3];run=Path('D:/SeaplaneVR-Authoring/new-island/art-native/aaa131-approach-perf-1')
r=json.loads((run/'result.json').read_text());assert r['result']=='OCEAN_WAVE1_TIMING_RESTORED' and not r['restore_errors'];rows=[]
for p in r['phases']:
 file=Path(p['csv']);raw=list(csv.reader(file.open()));assert raw[-1][:2]==['[HasHeaderRowAtEnd]','1'];header=raw[-2];data=[dict(zip(header,q)) for q in raw[1:-2]];assert len(data)==600
 metrics={}
 for key in ('FrameTime','GameThreadTime','RenderThreadTime','GPUTime','GPU/Translucency','GPU/Basepass','GPU/ShadowDepths','RHI/DrawCalls','GPUMem/LocalUsedMB'):
  values=sorted(float(q[key]) for q in data);assert all(v>=0 for v in values);metrics[key]=dict(median=statistics.median(values),p95=values[int(.95*(len(values)-1))])
 assert metrics['GPUTime']['median']>0
 dest=H/file.name;shutil.copyfile(file,dest)
 rows.append(dict(phase=p['selected'],frames=len(data),camera=p['camera'],csv=dest.name,sha256=hashlib.sha256(dest.read_bytes()).hexdigest(),metrics=metrics))
a=statistics.mean(rows[i]['metrics']['GPUTime']['median'] for i in (0,2));b=statistics.mean(rows[i]['metrics']['GPUTime']['median'] for i in (1,3))
result=dict(result='OCEAN_WAVE1_MONO_ABAB_COST_RECORDED',phases=rows,original_median_mean_ms=a,candidate_median_mean_ms=b,relative_percent=(b/a-1)*100,scope='Single offshore approach camera, four600frame phases, editor viewport and host conditions only. Camera checked at each phase start; CSV has no View channel. No concurrent screenshots during measurement. Not headset/native90Hz or whole-scene budget acceptance.')
(H/'cost-summary.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='phases'},indent=2))
