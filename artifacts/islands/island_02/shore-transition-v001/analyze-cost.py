"""Analyze both completed local material comparisons; no VR acceptance inferred."""
from pathlib import Path
import csv,hashlib,json,math,statistics,shutil
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game')
BASE=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
KEYS=['GPUTime','FrameTime','GameThreadTime','RenderThreadTime','RHIThreadTime','GPU/Basepass','GPU/ShadowDepths','GPU/Prepass','GPU/PostProcessing','GPU/SlateUI','RHI/DrawCalls','RHI/PrimitivesDrawn','GPUMem/LocalUsedMB']

def run():
 result=dict(result='TWO_VIEW_SHORE_TRANSITION_COST_ANALYZED',scope='Mono D3D11 SM5 editor at100% screen percentage. Six material bindings on two actors switch in six balanced stages per view; qualified shoreline geometry and matching depth remain constant. Not played flight, stereo or native90 acceptance. Both material sets are loaded throughout, so stage VRAM does not measure added resident asset memory.',views={})
 for view in ['close','aerial']:
  out=BASE/('aaa04-transition-cost-close-1' if view=='close' else 'aaa04-transition-cost-aerial-1');r=json.loads((out/'result.json').read_text());assert r['result']=='SHORE_REVIEW_PASS' and not r['restore_errors'] and len(r['stages'])==6
  profiles=[]
  for stage in r['stages']:
   p=ROOT/'unreal/SeaplaneVR/Saved/Profiling/CSV'/stage['file'];data=list(csv.reader(p.open(encoding='utf-8-sig',newline='')));meta=dict(zip(data[-1][::2],data[-1][1::2]));header=data[-2];raw=data[1:-2]
   assert meta['[HasHeaderRowAtEnd]']=='1' and len(raw)==240 and header[:len(data[0])]==data[0]
   stats={}
   for key in KEYS:
    assert header.count(key)==1,key
    i=header.index(key);values=[float(row[i] or 0) for row in raw[5:-5]];assert all(math.isfinite(x) and x>=0 for x in values)
    if key=='GPUTime':assert min(values)>0
    stats[key]=dict(median=statistics.median(values),p95=sorted(values)[int(.95*(len(values)-1))])
   copy=out/p.name
   if copy.exists():assert copy.read_bytes()==p.read_bytes()
   else:shutil.copy2(p,copy)
   profiles.append(dict(control=stage['material'],file=p.name,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),raw_frames=240,kept_frames=230,metadata=meta,stats=stats))
  pairs=[]
  for i in [0,2,4]:
   pair={row['control']:row for row in profiles[i:i+2]};assert set(pair)=={'candidate','previous'}
   pairs.append({key:pair['candidate']['stats'][key]['median']-pair['previous']['stats'][key]['median'] for key in KEYS})
  result['views'][view]=dict(profiles=profiles,candidate_minus_previous_median=pairs,candidate_gpu_medians_ms=[row['stats']['GPUTime']['median'] for row in profiles if row['control']=='candidate'],restore_errors=r['restore_errors'])
 path=Path(__file__).parent/'cost-analysis.json';assert not path.exists();path.write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps({k:dict(candidate_gpu_medians_ms=v['candidate_gpu_medians_ms'],gpu_deltas_ms=[p['GPUTime'] for p in v['candidate_minus_previous_median']],frame_deltas_ms=[p['FrameTime'] for p in v['candidate_minus_previous_median']]) for k,v in result['views'].items()},indent=2))

if __name__=='__main__':run()
