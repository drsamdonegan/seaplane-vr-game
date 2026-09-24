from pathlib import Path
import csv,json,statistics,math,shutil
H=Path(__file__).parent;B=Path('D:/SeaplaneVR-Authoring/new-island/art-native/aaa72-column-cost-1');r=json.loads((B/'result.json').read_text());assert r['result']=='WATER_MOUTH1_TIMING_RESTORED';rows=[]
metrics=['FrameTime','GameThreadTime','RenderThreadTime','GPUTime','GPU/Translucency','RHI/DrawCalls','GPUMem/LocalUsedMB','PhysicalUsedMB']
for p in r['phases']:
 f=Path(p['csv']);data=list(csv.reader(f.open(encoding='utf-8-sig',newline='')));header=data[-2];assert data[-1][:2]==['[HasHeaderRowAtEnd]','1'];samples=data[1:-2];assert len(samples)==600
 def values(k):return [float(x[header.index(k)]) for x in samples]
 assert min(values('GPUTime'))>0
 stats={}
 for k in metrics:
  vals=values(k);assert all(math.isfinite(x) for x in vals);ordered=sorted(vals);stats[k]=dict(median=statistics.median(vals),p95=ordered[569],maximum=max(vals))
 shutil.copy2(f,B/f.name);rows.append(dict(material=p['bake'],frames=600,statistics=stats,csv=f.name))
out=dict(result='COAST_COLUMN_ABAB_METRICS_VERIFIED',phases=rows,scope='600 frames per phase at the same coast camera. ClearShelf04/ColumnShelf03/ClearShelf04/ColumnShelf03 on identical visible shelf03 with shadows. Monoscopic editor; no headset or global performance claim.')
(H/'timing-summary.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
