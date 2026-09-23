from pathlib import Path
import csv,json,hashlib,statistics,math,shutil
H=Path(__file__).parent;R=H.parents[3]
receipt=json.loads((H/'cost-receipt.json').read_text());assert receipt['result']=='CLIFF_COVERAGE_ABBA_RESTORED' and len(receipt['stages'])==8
profiles=[]
for stage in receipt['stages']:
 p=R/'unreal/SeaplaneVR/Saved/Profiling/CSV'/stage['file'];data=list(csv.reader(p.open(newline='',encoding='utf-8-sig')));header=data[-2];rows=data[1:-2];assert len(rows)==900 and data[-1][:2]==['[HasHeaderRowAtEnd]','1'] and header[:len(data[0])]==data[0]
 stats={}
 for key in header:
  if key not in ('FrameTime','GameThreadTime','RenderThreadTime','GPUTime','GPUMem/LocalUsedMB','PhysicalUsedMB','RHI/DrawCalls') and not key.startswith('GPU/'):continue
  ix=header.index(key);values=[float(row[ix]) for row in rows];assert all(math.isfinite(v) and v>=0 for v in values);ordered=sorted(values)
  stats[key]=dict(median=statistics.median(values),p95=ordered[math.ceil(.95*len(values))-1],p99=ordered[math.ceil(.99*len(values))-1],min=min(values),max=max(values))
 assert stats['GPUTime']['min']>0
 with p.open('rb') as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
 profiles.append(dict(**stage,frames=900,sha256=digest,statistics=stats,metadata=data[-1]));shutil.copy2(p,H/p.name)
summary={m:{metric:[p['statistics']['GPUTime'][metric] for p in profiles if p['material']==m] for metric in ('median','p95','p99','max')} for m in ('original','candidate')}
by_view={view:{m:{metric:[p['statistics']['GPUTime'][metric] for p in profiles if p['material']==m and p['view']==view] for metric in ('median','p95','p99','max')} for m in ('original','candidate')} for view in ('west','arch')}
r=dict(by_view=by_view,result='COMPLETE_7200_FRAME_CLIFF_COVERAGE_ABBA_DATA',summary=summary,profiles=profiles,scope=receipt['scope'],limitations='All900 rows/stage retained. Camera held by native callback, no per-row pose columns. Animation phases differ. Editor monoscopic timing, not 90Hz/stereo proof.')
(H/'performance.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(by_view,indent=2))
