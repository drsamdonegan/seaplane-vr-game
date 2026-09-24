from pathlib import Path
import csv,json,hashlib,shutil,sys
import numpy as np
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;A=R/'docs/audits/new-island/2026-09-19-arrival-camp';C=R/'unreal/SeaplaneVR/Saved/Profiling/CSV';out={}
run=sys.argv[1] if len(sys.argv)>1 else 'aaa06-arrival1-perf-1'
columns=['FrameTime','GPUTime','RenderThreadTime','GameThreadTime','GPU/Basepass','GPU/ShadowDepths','GPU/RenderVelocities','DrawCall/RenderVelocities','RHI/DrawCalls','RHI/PrimitivesDrawn','GPUMem/LocalUsedMB']
for phase in ['baseline','arrival']:
 p=C/(run+'-'+phase+'.csv');raw=list(csv.DictReader(p.open()));rows=[]
 for row in raw:
  try:
   x={k:float(row[k]) for k in columns}
   if x['FrameTime']>0:rows.append(x)
  except (ValueError,TypeError,KeyError):pass
 selected=rows[30:-4];assert len(selected)>300
 out[phase]=dict(raw_frames=len(rows),measured_frames=len(selected),metrics={k:dict(median=float(np.median([r[k] for r in selected])),p95=float(np.percentile([r[k] for r in selected],95))) for k in columns},sha256=hashlib.sha256(p.read_bytes()).hexdigest());shutil.copyfile(p,A/(run+'-'+phase+'.csv'))
result=dict(result='BOUNDED_EDITOR_AB_RECORDED',scope='Fixed camp/jetty arrival camera, same running monoscopic editor. Ten seconds per phase after warmup; exclude first30 and final4 frames. No screenshots during profiling. Not a statistical equivalence study or packaged/VR acceptance.',phases=out,median_gpu_delta_ms=out['arrival']['metrics']['GPUTime']['median']-out['baseline']['metrics']['GPUTime']['median'])
(H/(run+'-performance.json')).write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
