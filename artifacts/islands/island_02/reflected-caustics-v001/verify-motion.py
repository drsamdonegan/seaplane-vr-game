"""Verify the packaged moving diagnostic camera sequence from logs and native CSV poses."""
from pathlib import Path
import json,csv,math,statistics,hashlib,sys
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
run=R/'gates/journey-package'/(sys.argv[1] if len(sys.argv)>1 else 'runtime-reflected-caustics-motion-1')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
assert read(run/'result.json')['result']=='PACKAGED_CAMERA_CAPTURE_PASS'
plan=read(run/'review-plan.json');result=[]
for kind in ('wall','waterline'):
 path=run/'User/Saved/Profiling/CSV'/(run.name+'-'+kind+'.csv')
 data=list(csv.reader(path.open(encoding='utf-8-sig',newline='')));header=data[-2];rows=data[1:-2]
 assert len(rows)==1200 and data[-1][:2]==['[HasHeaderRowAtEnd]','1']
 poses=[p for p in plan['poses'] if p['kind']==kind];visited=set();position_error=0;direction_error=0
 for row in rows:
  v=[float(row[header.index(k)]) for k in ('View/PosX','View/PosY','View/PosZ')]
  pose=min(poses,key=lambda p:sum((p['position_cm'][i]-v[i])**2 for i in range(3)))
  error=max(abs(pose['position_cm'][i]-v[i]) for i in range(3));assert error<.02,error
  visited.add(pose['index']);position_error=max(position_error,error)
  pitch,yaw,_=map(math.radians,pose['rotation_deg']);direction=[math.cos(pitch)*math.cos(yaw),math.cos(pitch)*math.sin(yaw),math.sin(pitch)]
  error=max(abs(float(row[header.index(k)])-direction[i]) for i,k in enumerate(('View/ForwardX','View/ForwardY','View/ForwardZ')));assert error<.001,error;direction_error=max(direction_error,error)
 if kind=='wall':
  assert len({tuple(p['position_cm']) for p in poses})==1 and len(visited)==1,'Stationary wall animation review must hold the exact camera'
 else:assert len(visited)>=140,len(visited)
 stats={}
 for key in ('FrameTime','GameThreadTime','RenderThreadTime','GPUTime','RHI/DrawCalls','GPUMem/LocalUsedMB','PhysicalUsedMB'):
  vals=[float(row[header.index(key)]) for row in rows];assert all(math.isfinite(v) for v in vals)
  if key=='GPUTime':assert min(vals)>0
  stats[key]=dict(median=statistics.median(vals),p95=sorted(vals)[1139],maximum=max(vals))
 result.append(dict(kind=kind,frames=1200,distinct_verified_poses=len(visited),position_error_cm=position_error,direction_error=direction_error,statistics=stats,csv_sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
record=dict(result='PACKAGED_CAMERA_MOTION_VERIFIED',sequences=result,scope=plan['scope']+' Native1200frame telemetry/path verifies positions and directions. Selected image samples are reviewed separately; frame timings include deferred command overhead.',whole_goal_accepted=False)
(run/'motion-metrics.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record))
