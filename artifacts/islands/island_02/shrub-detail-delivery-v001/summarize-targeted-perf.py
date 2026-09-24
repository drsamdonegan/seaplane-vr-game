from pathlib import Path
import csv,json,hashlib,statistics,math,sys,shutil
H=Path(__file__).parent;run=sys.argv[1];out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run;r=json.loads((out/'result.json').read_text(encoding='utf-8'));assert r['result']=='SHRUB_DETAIL1_TIMING_RESTORED',r;phases=[]
for phase in r['phases']:
 p=Path(phase['csv']);rows=list(csv.reader(p.open(newline='')));header=rows[-2];assert header[:len(rows[0])]==rows[0];frames=rows[1:-2];assert len(frames)==600;metrics={}
 for key in ('GPUTime','FrameTime','RHI/DrawCalls','GPU/Basepass','GPU/Translucency','GPU/ShadowDepths','GPUMem/LocalUsedMB'):
  if key not in header:continue
  i=header.index(key);values=sorted(float(row[i]) for row in frames);metrics[key]=dict(median=statistics.median(values),p95=values[math.ceil(.95*len(values))-1],maximum=max(values))
 shutil.copyfile(p,H/p.name);phases.append(dict(candidate=phase['candidate'],frames=600,csv=p.name,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),metrics=metrics))
assert [p['candidate'] for p in phases]==[False,True,False,True]
deltas=[phases[i+1]['metrics']['GPUTime']['median']-phases[i]['metrics']['GPUTime']['median'] for i in (0,2)]
r=dict(result='SHRUB_TARGETED_ABAB_SUMMARIZED',phases=phases,paired_gpu_median_delta_ms=deltas,scope='Same fixed whole-island aerial camera; compares original shrubs against finer LOD2 leaves on420understorey plants in3groups;589large shrubs unchanged, native mono editor timing. Phase camera checked; CSV does not prove every frame camera. Raw hitches retained; not headset90Hz acceptance.',whole_goal_accepted=False)
(H/'targeted-performance-summary.json').write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8');print(json.dumps(dict(gpu=[p['metrics']['GPUTime']['median'] for p in phases],paired_delta=deltas)))
