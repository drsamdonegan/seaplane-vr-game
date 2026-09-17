"""Summarize every CSV frame; retain spikes and label editor-only measurements."""
from pathlib import Path
import csv,json,hashlib,math,statistics,shutil
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;run=Path('D:/SeaplaneVR-Authoring/new-island/art-native/aaa04-art70-cost-1');receipt=json.loads((run/'result.json').read_text());assert receipt['result']=='ART70_RUNTIME_REVIEW_RESTORED' and not receipt['restore_errors'] and not receipt['error'];assert len(receipt['stages'])==8
required=['GPUTime','GameThreadTime','RenderThreadTime','RHIThreadTime','FrameTime','GPU/Basepass','GPU/ShadowDepths','GPU/Prepass','GPU/PostProcessing','GPU/SlateUI','RHI/DrawCalls','GPUMem/LocalUsedMB','PhysicalUsedMB'];records=[]
for stage in receipt['stages']:
    source=R/'unreal/SeaplaneVR/Saved/Profiling/CSV'/stage['file'];rows=list(csv.reader(source.open(encoding='utf-8-sig',newline='')));header=rows[-2];meta=dict(zip(rows[-1][::2],rows[-1][1::2]));assert meta['[HasHeaderRowAtEnd]']=='1' and header[:len(rows[0])]==rows[0];raw=rows[1:-2];assert len(raw)==300
    stats={}
    for name in required+[x for x in ['GPU/Translucency','GPU/Distortion','TextureStreaming/DesiredDataLoadedPercent','TextureStreaming/WantedMips','TextureStreaming/StreamingPool'] if x in header]:
        assert header.count(name)==1,name;idx=header.index(name);values=[float(row[idx] or 0) for row in raw];assert all(math.isfinite(x) and x>=0 for x in values);s=sorted(values)
        stats[name]=dict(median=statistics.median(s),p95=s[math.ceil(len(s)*.95)-1],p99=s[math.ceil(len(s)*.99)-1],min=s[0],max=s[-1],samples_over_25=sum(x>25 for x in s) if name in ['GPUTime','GameThreadTime','RenderThreadTime','RHIThreadTime','FrameTime'] else None)
    assert stats['GPUTime']['min']>0
    target=run/stage['file'];shutil.copyfile(source,target);digest=hashlib.sha256(target.read_bytes()).hexdigest();records.append(dict(**stage,raw_frames=300,kept_frames=300,sha256=digest,metadata=meta,stats=stats))
result=dict(result='ART70_EDITOR_CSV_ANALYZED',map_sha256=receipt['map_sha256'],profiles=records,scope='All2400frames across four warmed held views, two visits each. Mono D3D11/SM5 forward MSAA4 editor at100%screen percentage. CPU/Slate/agent background activity is included. System resolution metadata is not proof of actual viewport dimensions. No screenshot captures during these samples. Not packaged or headset performance acceptance.')
(H/'performance.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps([dict(view=x['view'],gpu=x['stats']['GPUTime'],game=x['stats']['GameThreadTime'],render=x['stats']['RenderThreadTime'],local_gpu_memory_mb=x['stats']['GPUMem/LocalUsedMB']['median'],draw_calls=x['stats']['RHI/DrawCalls']['median']) for x in records],indent=2))
