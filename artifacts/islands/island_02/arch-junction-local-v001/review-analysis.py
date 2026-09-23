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
motion=read(M/'result.json');assert motion['result']=='ARCH_LOCAL1_MOTION_RESTORED' and motion['error'] is None and motion['restore_errors']==[]
frames=read(M/'capture-times.json');assert len(frames)==40
samples=motion['samples'];start=np.array(samples[0]['position_cm']);end=np.array(samples[-1]['position_cm']);direction=end-start;assert abs(np.linalg.norm(direction)-4000)<.05
fracs=[];errors=[];dt=[]
for i,f in enumerate(frames):
 p=M/(f['name']+'.png');assert sha(p)==f['sha256'];assert read(M/(f['name']+'.json'))==f
 with Image.open(p) as im:assert im.size==(2038,788)
 pos=np.array([f['cameraLocation'][k] for k in ('x','y','z')]);a=np.dot(pos-start,direction)/np.dot(direction,direction);fracs.append(float(a));errors.append(float(np.linalg.norm(pos-(start+a*direction))));assert f['cameraFOV']==90
 assert f['cameraRotation']['roll']==0
 if i:dt.append(f['request_host_seconds']-frames[i-1]['request_host_seconds']);assert dt[-1]>0
assert min(fracs)>=-.00001 and max(fracs)<=1.00001 and np.diff(fracs).min()>=-.00001 and max(errors)<.02
assert len({s['engine_frame'] for s in samples})==len(samples)
write('motion-verification.json',dict(result='MOTION_FRAMES_POSE_HASH_VERIFIED',frames=40,samples=len(samples),first_fraction=fracs[0],last_fraction=fracs[-1],path_m=40,maximum_off_path_cm=max(errors),request_span_seconds=frames[-1]['request_host_seconds']-frames[0]['request_host_seconds'],maximum_request_gap_seconds=max(dt),median_request_gap_seconds=float(np.median(dt)),restored=True,scope='Forty actual monoscopic editor captures on a camera path. Screenshot sampling is not continuous video, aircraft taxi, collision, stereo or performance acceptance.'))
sheet=Image.new('RGB',(1020,4*222),(24,24,24));draw=ImageDraw.Draw(sheet);chosen=[0,5,10,15,20,25,30,39]
for row,i in enumerate(chosen):
 x=(row%2)*510;y=(row//2)*222
 with Image.open(M/f'native-{i:03d}.png') as im:sheet.paste(im.resize((509,197),Image.Resampling.LANCZOS),(x,y+25))
 draw.text((x+8,y+6),f"native-{i:03d} | host {frames[i]['request_host_seconds']:.3f}s | path {fracs[i]:.4f}",fill=(255,255,255))
sheet.save(H/'motion-contact.png')
perf=read(D/'aaa167-local-perf-start/result.json');assert perf['result']=='ARCH_LOCAL1_TIMING_RESTORED' and perf['error'] is None and perf['restore_errors']==[]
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
print(json.dumps(dict(motion=read(H/'motion-verification.json'),timing=rows,deltas=deltas)))
