"""Summarize actual finite CSV captures without treating editor values as VR proof."""
from pathlib import Path
import csv,json,statistics,sys,hashlib
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game')
run=sys.argv[1];folder=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run
r=json.loads((folder/'result.json').read_text());assert r['result']=='SHORE_REVIEW_PASS' and not r['restore_errors']
result=dict(run=run,config_sha256=r['config_sha256'],scope=r['scope'],stages=[])
for stage in r['stages']:
    p=ROOT/'unreal/SeaplaneVR/Saved/Profiling/CSV'/stage['file'];rows=list(csv.DictReader(p.open(newline='',encoding='utf-8-sig')))
    values={k:[] for k in ['GPUTime','FrameTime','GameThreadTime','RenderThreadTime','MemoryFreeMB']};frames=0
    for row in rows:
        if (row.get('EVENTS') or '').startswith('[') or row.get('EVENTS')=='EVENTS':continue
        try:float(row['FrameTime'])
        except (ValueError,TypeError):continue
        frames+=1
        for key in values:
            try:v=float(row[key])
            except (ValueError,TypeError,KeyError):continue
            if v>0:values[key].append(v)
    assert frames==240,frames
    result['stages'].append(dict(stage,frames=frames,csv_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),statistics={k:dict(samples=len(v),median=statistics.median(v),p95=sorted(v)[min(len(v)-1,int(.95*len(v)))]) for k,v in values.items() if v}))
previous=[x['statistics']['GPUTime']['median'] for x in result['stages'] if x['material']=='previous']
candidate=[x['statistics']['GPUTime']['median'] for x in result['stages'] if x['material']=='candidate']
result.update(previous_GPU_ms=previous,candidate_GPU_ms=candidate,median_GPU_delta_ms=statistics.median(candidate)-statistics.median(previous),VR_acceptance=False)
(folder/'cost-summary.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k!='stages'}))
