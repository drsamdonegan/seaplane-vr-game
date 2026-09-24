from pathlib import Path
import csv,json,hashlib,statistics,math,shutil
H=Path(__file__).parent;R=H.parents[3];run=Path('D:/SeaplaneVR-Authoring/new-island/art-native/aaa172-qualified-cost');receipt=json.loads((run/'result.json').read_text())
assert receipt['result']=='COHERENT_VOLUME_ABBA_RESTORED' and not receipt['restore_errors'] and len(receipt['stages'])==12
groups={};profiles=[]
for stage in receipt['stages']:
 p=R/'unreal/SeaplaneVR/Saved/Profiling/CSV'/stage['file'];data=list(csv.reader(p.open(newline='',encoding='utf-8-sig')));header=data[-2];rows=data[1:-2];assert len(rows)==240 and data[-1][:2]==['[HasHeaderRowAtEnd]','1'] and header[:len(data[0])]==data[0]
 stats={}
 for key in ['FrameTime','GameThreadTime','RenderThreadTime','GPUTime','GPUMem/LocalUsedMB','PhysicalUsedMB','RHI/DrawCalls']:
  ix=header.index(key);values=[float(row[ix]) for row in rows];assert all(math.isfinite(v) and v>=0 for v in values);ordered=sorted(values)
  stats[key]=dict(median=statistics.median(values),p95=ordered[math.ceil(.95*len(values))-1],min=min(values),max=max(values))
 assert stats['GPUTime']['min']>0
 with p.open('rb') as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
 profiles.append(dict(**stage,frames=240,sha256=digest,statistics=stats,metadata=data[-1]));shutil.copy2(p,H/p.name)
 groups.setdefault(stage['view'],{}).setdefault(stage['material'],[]).append(stats['GPUTime']['median'])
summary={v:dict(g,mean_candidate_minus_original_ms=statistics.mean(g['candidate'])-statistics.mean(g['original'])) for v,g in groups.items()}
r=dict(result='COMPLETE_2880_FRAME_ABBA_DATA',views=summary,profiles=profiles,scope=receipt['scope'],limitations='All240rows per profile retained; no percentile trimming. Native callback holds requested camera and material; editor CSV has no View pose columns, so this is not a per-row pose proof. Animation phases differ. No native90Hz/stereo acceptance.')
(H/'performance.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(summary,indent=2))
