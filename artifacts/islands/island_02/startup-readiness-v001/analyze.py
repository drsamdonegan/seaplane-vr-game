"""Correlate actual CSV view transitions and streaming state; no timing acceptance."""
from pathlib import Path
import json,csv,math,re,hashlib,sys
H=Path(__file__).parent; R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
planfile=sys.argv[1] if len(sys.argv)>1 else 'review-plan.json'
plan=read(H/planfile); run=R/'gates/journey-package'/plan['run']
assert read(run/'result.json')['result']=='PACKAGED_CAMERA_CAPTURE_PASS'
file=run/'User/Saved/Profiling/CSV'/(plan['run']+'.csv')
raw=list(csv.reader(file.open(encoding='utf-8-sig')))
assert raw[-1][0]=='[HasHeaderRowAtEnd]'
header=raw[-2]; data=[{k:float(v) if v and k!='EVENTS' else v for k,v in zip(header,row)} for row in raw[1:-2]]
assert len(data)==plan['csv_frames'],len(data)
metrics=[k for k in header if k.startswith(('TextureStreaming/','Shaders/','PSO/','LevelStreaming/'))]+['FrameTime','FileIO/PerFrameKB']
elapsed=[];total=0
for row in data:
 elapsed.append(total);total+=row['FrameTime']/1000
pose_checks=[]
for n,pose in enumerate(plan['views']):
 first=pose['scheduled_frame'];last=plan['views'][n+1]['scheduled_frame'] if n+1<len(plan['views']) else len(data)
 pitch,yaw,_=map(math.radians,pose['rotation_deg']);fwd=[math.cos(pitch)*math.cos(yaw),math.cos(pitch)*math.sin(yaw),math.sin(pitch)]
 position_error=max(math.dist([r['View/Pos'+axis] for axis in 'XYZ'],pose['position_cm']) for r in data[first:last])
 forward_error=max(math.dist([r['View/Forward'+axis] for axis in 'XYZ'],fwd) for r in data[first:last])
 assert position_error<.03 and forward_error<.001,(pose['name'],position_error,forward_error)
 pose_checks.append(dict(name=pose['name'],first_csv_row=first,frames=last-first,max_position_error_cm=position_error,max_forward_error=forward_error))
transitions=[]
for pose in plan.get('telemetry_poses',plan['views']):
 indices=[i for i,row in enumerate(data) if math.dist([row['View/Pos'+axis] for axis in 'XYZ'],pose['position_cm'])<.03]
 assert indices and indices==list(range(indices[0],indices[-1]+1))
 samples=[]
 for delta in (0,1,8,30,120,400):
  i=indices[0]+delta;assert i in indices
  samples.append(dict(relative_csv_frame=delta,csv_row=i,elapsed_since_first_pose_s=elapsed[i]-elapsed[indices[0]],metrics={k:data[i].get(k) for k in metrics}))
 pitch,yaw,_=map(math.radians,pose['rotation_deg']);forward=[math.cos(pitch)*math.cos(yaw),math.cos(pitch)*math.sin(yaw),math.sin(pitch)]
 assert max(math.dist([data[i]['View/Forward'+axis] for axis in 'XYZ'],forward) for i in indices)<.001
 transitions.append(dict(name=pose['name'],first_csv_row=indices[0],last_csv_row=indices[-1],elapsed_capture_s=elapsed[indices[0]],samples=samples))
log=(run/'game.log').read_text(errors='replace')
shots=[]
for shot in plan['shots']:
 p=run/(shot['name']+'.png');assert p.exists()
 receipt=[line for line in log.splitlines() if ('Screenshot saved' in line or 'Screenshot successfully saved' in line) and shot['name']+'.png' in line]
 shots.append(dict(**shot,path=str(p),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),native_receipts=receipt))
result=dict(result='PACKAGED_READINESS_TELEMETRY_PARSED',csv_frames=len(data),capture_duration_s=total,pose_checks=pose_checks,transitions=transitions,shots=shots,home_early_metrics=[dict(csv_row=i,elapsed_s=elapsed[i],metrics={k:data[i].get(k) for k in metrics}) for i in (0,8,30,65)],scope=plan['scope'],visual_review_file='visual-review.json')
(H/('approach-telemetry.json' if planfile=='approach-plan.json' else 'telemetry.json')).write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(dict(result=result['result'],csv_frames=len(data),duration_s=total,transitions=[{k:t[k] for k in ('name','first_csv_row','last_csv_row','elapsed_capture_s')} for t in transitions]),indent=2))
