"""Summarize actual finite paired CSV data; do not treat desktop as VR evidence."""
from pathlib import Path
import csv,hashlib,json,math,statistics,shutil
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');HERE=Path(__file__).parent
receipt=json.loads(Path('D:/SeaplaneVR-Authoring/new-island/art-native/aaa05-ground-coverage-cost-1/result.json').read_text())
assert receipt['result']=='SHORE_DIAGNOSTIC_PASS' and not receipt['restore_errors'] and len(receipt['stages'])==6
dest=HERE/'cost-csv';dest.mkdir(exist_ok=False);profiles=[]
keys=['GPUTime','GPU/Basepass','GPU/ShadowDepths','GPU/Prepass','RHI/DrawCalls','GPUMem/LocalUsedMB']
for stage in receipt['stages']:
    file=ROOT/'unreal/SeaplaneVR/Saved/Profiling/CSV'/stage['file'];rows=list(csv.reader(file.open(encoding='utf-8-sig',newline='')))
    meta=dict(zip(rows[-1][::2],rows[-1][1::2]));header=rows[-2];assert meta['[HasHeaderRowAtEnd]']=='1' and header[:len(rows[0])]==rows[0]
    data=rows[1:-2];assert len(data)>100;raw=data[5:-5];stats={}
    for key in keys:
        assert header.count(key)==1;idx=header.index(key);values=[float(v[idx] or 0) for v in raw];assert all(math.isfinite(v) and v>=0 for v in values)
        stats[key]=dict(median=statistics.median(values),p95=sorted(values)[math.ceil(.95*len(values))-1],min=min(values),max=max(values))
    assert stats['GPUTime']['min']>0;shutil.copy2(file,dest/file.name)
    profiles.append(dict(**stage,sha256=hashlib.sha256(file.read_bytes()).hexdigest(),metadata=meta,raw_frames=len(data),kept_frames=len(raw),stats=stats))
pairs=[]
for i in [0,2,4]:
    pair={v['material']:v for v in profiles[i:i+2]};assert set(pair)=={'previous','corrected'}
    pairs.append({k:pair['previous']['stats'][k]['median']-pair['corrected']['stats'][k]['median'] for k in keys})
r=dict(scope=receipt['scope'],meaning='previous is GroundCoverageV1 candidate; corrected is saved SurfaceV8 baseline',profiles=profiles,candidate_minus_baseline=pairs,candidate_gpu_medians_ms=[v['stats']['GPUTime']['median'] for v in profiles if v['material']=='previous'])
(HERE/'cost-analysis.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k!='profiles'},indent=2))
