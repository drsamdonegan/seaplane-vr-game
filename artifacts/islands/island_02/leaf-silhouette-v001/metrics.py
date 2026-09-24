from pathlib import Path
import json,csv,statistics,hashlib
H=Path(__file__).parent;B=Path('D:/SeaplaneVR-Authoring/new-island/art-native');R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
receipt=read(B/'aaa74-edge-timing-1/result.json');assert receipt['result']=='WATER_MOUTH1_TIMING_RESTORED' and not receipt['restore_errors'];rows=[]
def pct(v,f):
 v=sorted(v);x=(len(v)-1)*f;i=int(x);return v[i]+(v[min(i+1,len(v)-1)]-v[i])*(x-i)
for phase in receipt['phases']:
 p=Path(phase['csv']);raw=p.read_bytes();data=list(csv.reader(raw.decode('utf-8-sig').splitlines()));head=data[-2];assert data[-1][:2]==['[HasHeaderRowAtEnd]','1'];assert head[:len(data[0])]==data[0];values=[]
 for row in data[1:-2]:
  assert len(row)<=len(head);values.append(dict(zip(head,row)))
 assert len(values)==600,len(values)
 stats={}
 for key in ('FrameTime','GPUTime','GPU/ShadowDepths','GPU/Basepass','RHI/DrawCalls','RHI/PrimitivesDrawn'):
  vals=[float(row[key]) for row in values];stats[key]=dict(median=statistics.median(vals),p95=pct(vals,.95),maximum=max(vals))
 rows.append(dict(variant=phase['bake'],frames=len(values),statistics=stats,csv=str(p),sha256=hashlib.sha256(raw).hexdigest()))
result=dict(result='LEAF_EDGE_ABAB_METRICS_VERIFIED',phases=rows,scope=receipt['scope'],camera=receipt['camera']);(H/'timing-summary.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps([dict(variant=x['variant'],gpu=x['statistics']['GPUTime'],draws=x['statistics']['RHI/DrawCalls']['median']) for x in rows]))
