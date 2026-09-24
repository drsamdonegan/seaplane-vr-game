"""Read eight actual 240-frame CSV stages, excluding UE metadata footers."""
from pathlib import Path
import csv,json,statistics,sys,hashlib
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game')
folder=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/sys.argv[1]
r=json.loads((folder/'result.json').read_text());assert r['result']=='SUBSTRATE_REVIEW_PASS' and not r['restore_errors']
assert len(r['stages'])==8
report=dict(scope=r['scope'],stages=[],views={})
for stage in r['stages']:
    path=ROOT/'unreal/SeaplaneVR/Saved/Profiling/CSV'/stage['file'];values={k:[] for k in ('GPUTime','FrameTime','GameThreadTime','RenderThreadTime','MemoryFreeMB')};count=0
    for row in csv.DictReader(path.open(newline='',encoding='utf-8-sig')):
        if (row.get('EVENTS') or '').startswith('[') or row.get('EVENTS')=='EVENTS':continue
        try:float(row['FrameTime'])
        except (ValueError,TypeError):continue
        count+=1
        for key in values:
            try:value=float(row[key])
            except (ValueError,TypeError,KeyError):continue
            if value>0:values[key].append(value)
    assert count==240,count
    (folder/stage['file']).write_bytes(path.read_bytes())
    report['stages'].append(dict(stage,frames=count,csv_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),statistics={k:dict(samples=len(v),median=statistics.median(v),p95=sorted(v)[min(len(v)-1,int(.95*len(v)))]) for k,v in values.items() if v}))
for view in ('boundary','overhead'):
    rows=[x for x in report['stages'] if x['view']==view]
    previous=[x['statistics']['GPUTime']['median'] for x in rows if x['material']=='previous']
    candidate=[x['statistics']['GPUTime']['median'] for x in rows if x['material']=='candidate']
    report['views'][view]=dict(previous_GPU_ms=previous,candidate_GPU_ms=candidate,median_GPU_delta_ms=statistics.median(candidate)-statistics.median(previous))
report['VR_acceptance']=False
(folder/'cost-summary.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report['views']))
