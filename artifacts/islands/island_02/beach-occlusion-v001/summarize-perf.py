"""Read complete engine CSVs and retain exact timing observations for the beach contact shading."""
from pathlib import Path
import csv,json,hashlib,statistics,math,sys,shutil
H=Path(__file__).parent
B=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
run=B/sys.argv[1];r=json.loads((run/'result.json').read_text())
assert r['result']=='BEACH_OCCLUSION1_TIMING_RESTORED' and not r['restore_errors']
metrics=['FrameTime','GameThreadTime','RenderThreadTime','GPUTime','GPU/Basepass','GPU/ShadowDepths','GPU/Translucency','RHI/DrawCalls','RHI/PrimitivesDrawn']
result=[]
for phase in r['phases']:
 p=Path(phase['csv']);data=list(csv.reader(p.open(newline='',encoding='utf-8-sig')))
 header=data[-2];assert header[:len(data[0])]==data[0] and data[-1][:2]==['[HasHeaderRowAtEnd]','1']
 rows=data[1:-2];assert len(rows)==600
 def values(k):
  i=header.index(k);assert all(i<len(x) for x in rows);return [float(x[i]) for x in rows]
 for i,k in enumerate(['View/PosX','View/PosY','View/PosZ']):
  if k in header:assert max(abs(v-r['camera']['position_cm'][i]) for v in values(k))<.02
 stats={}
 for k in metrics+[k for k in header if 'Planar' in k]:
  if k not in header:continue
  vals=values(k);assert all(math.isfinite(x) for x in vals)
  stats[k]=dict(median=statistics.median(vals),p95=sorted(vals)[math.ceil(.95*len(vals))-1],maximum=max(vals))
 assert stats['GPUTime']['median']>0
 dst=run/p.name;shutil.copy2(p,dst)
 result.append(dict(phase=phase,statistics=stats,csv_sha256=hashlib.sha256(dst.read_bytes()).hexdigest(),metadata=data[-1]))
record=dict(result='NATIVE_BEACH_CONTACT_TIMINGS_VERIFIED',camera=r['camera'],phases=result,scope='ABAB toggles seven material overrides: three terrain and four dry-stone groups.600frames each at exact native camera. Original result scope said three; executed helper select() includes four stone groups and full-world restoration proves exact state. Desktop mono only, not headset/played acceptance.',whole_goal_accepted=False)
(run/'metrics.json').write_text(json.dumps(record,indent=2))
print(json.dumps([dict(name=x['phase']['name'],bake=x['phase']['bake'],statistics=x['statistics']) for x in result],indent=2))
