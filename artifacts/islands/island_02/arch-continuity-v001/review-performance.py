"""Inspect retained native motion and ABAB timing; no scene mutation."""
from pathlib import Path
import json,hashlib,csv,shutil
import numpy as np
from PIL import Image,ImageDraw
H=Path(__file__).parent;R=H.parents[3];D=Path('D:/SeaplaneVR-Authoring/new-island/art-native');M=D/'aaa167-local-arch-motion'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(name,value):(H/name).write_text(json.dumps(value,indent=2)+'\n')
perf=read(D/'aaa168-local-perf-world-start/result.json');assert perf['result']=='ARCH_CONTINUITY1_TIMING_RESTORED' and perf['error'] is None and perf['restore_errors']==[]
rows=[];arrays=[]
for phase in perf['phases']:
 p=Path(phase['csv']);shutil.copy2(p,H/p.name)
 with p.open(newline='') as f:reader=csv.DictReader(f);allrows=[r for r in reader if r['EVENTS']!='EVENTS' and not r['EVENTS'].startswith('[HasHeaderRowAtEnd]')]
 assert len(allrows)==600,len(allrows)
 values={}
 for key in ('GPUTime','GPU/Basepass','GPU/ShadowDepths','GPU/Unaccounted','FrameTime','GameThreadTime','RenderThreadTime'):
  a=[]
  for row in allrows:
   try:x=float(row[key])
   except (KeyError,TypeError,ValueError):continue
   if np.isfinite(x):a.append(x)
  assert len(a)==600,(key,len(a));a=np.array(a);values[key]=dict(median_ms=float(np.median(a)),p95_ms=float(np.percentile(a,95)),max_ms=float(a.max()),max_row=int(a.argmax()),over_11_111_ms=int((a>1000/90).sum()));
 arrays.append(values);rows.append(dict(phase=phase['bake'],file=p.name,sha256=sha(p),samples=600,metrics=values))
deltas={key:[arrays[b][key]['median_ms']-arrays[a][key]['median_ms'] for a,b in ((0,1),(2,3))] for key in ('GPUTime','GPU/Basepass')}
write('performance-analysis.json',dict(result='ABAB_CSV_PARSED',rows=rows,paired_candidate_minus_baseline_median_ms=deltas,scope=perf['scope'],interpretation='All rows retained, including start/hitch rows. Medians describe this editor camera only. No VR90, clean pacing or played acceptance; compare paired consistency before drawing a shader-cost conclusion.'))
print(json.dumps(dict(deltas=deltas,rows=rows)))
