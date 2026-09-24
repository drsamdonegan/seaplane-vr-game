from pathlib import Path
import json,csv,shutil,numpy as np
H=Path(__file__).parent;B=Path('D:/SeaplaneVR-Authoring/new-island/art-native');r=json.loads((B/'aaa79-transmission15-timing/result.json').read_text());assert r['result']=='WATER_MOUTH1_TIMING_RESTORED';results=[]
for p in r['phases']:
 path=Path(p['csv']);shutil.copy2(path,H/path.name);rows=list(csv.reader(path.open()));head=rows[-2];data=rows[1:-2];assert len(data)==600 and head[:len(rows[0])]==rows[0] and rows[-1][:2]==['[HasHeaderRowAtEnd]','1'];stats={}
 for key in ['GPUTime','FrameTime','GPU/Translucency','GPU/Distortion','RHI/DrawCalls']:
  col=head.index(key);assert all(col<len(x) for x in data);v=np.array([float(x[col]) for x in data]);stats[key]=dict(median=float(np.median(v)),p95=float(np.percentile(v,95)),maximum=float(v.max()))
 results.append(dict(phase=p['bake'],frames=len(data),stats=stats));assert p['camera']==r['camera']
out=dict(result='BOUNDARY_TIMING_VERIFIED',phases=results,scope=r['scope']);(H/'timing-summary.json').write_text(json.dumps(out,indent=2));print(json.dumps(out))
