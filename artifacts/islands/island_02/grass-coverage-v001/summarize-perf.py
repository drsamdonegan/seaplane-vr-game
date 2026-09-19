from pathlib import Path
import csv,json,statistics,math,hashlib,sys
H=Path(__file__).parent;run=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/sys.argv[1];r=json.loads((run/'result.json').read_text());assert r['result']=='GRASS_COVERAGE1_ABAB_RESTORED';records=[];poses=[];sizes=[]
metrics=['GPUTime','GPU/Basepass','GPU/ShadowDepths','FrameTime','RHI/DrawCalls','GPUMem/LocalUsedMB']
for phase in r['phases']:
 p=Path(phase['csv']);rows=list(csv.reader(p.open(newline='',encoding='utf-8-sig')));head=rows[-2];assert head[:len(rows[0])]==rows[0] and rows[-1][:2]==['[HasHeaderRowAtEnd]','1'];data=rows[1:-2];assert len(data)==600;assert all(head.index(k)<min(map(len,data)) for k in metrics);stats={}
 for k in metrics:
  v=[float(x[head.index(k)]) for x in data];assert all(math.isfinite(x) for x in v);stats[k]=dict(median=statistics.median(v),p95=sorted(v)[569])
 assert phase['camera_at_start']==phase['camera_at_end'];poses.append(phase['camera_at_start']);size=[rows[-1][rows[-1].index('[systemresolution.res'+k+']')+1] for k in ['x','y']];sizes.append(size);records.append(dict(kind=phase['kind'],csv=p.name,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),frames=600,stats=stats))
assert all(p==poses[0] for p in poses) and all(z==sizes[0] for z in sizes)
out=dict(result='GRASS_COVERAGE1_ABAB_METRICS_VERIFIED',run=run.name,phases=records,csv_system_resolution=sizes[0],camera=poses[0],paired_gpu_delta_ms=[records[i+1]['stats']['GPUTime']['median']-records[i]['stats']['GPUTime']['median'] for i in [0,2]],scope='Same monoscopic editor beach close view; four alternating600-frame captures. Native camera readback at each capture start/end. Editor CSV does not provide View/Pos fields. No screenshots during measurements; not standalone/VR/native90Hz or statistical-equivalence acceptance.')
(H/'performance.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
