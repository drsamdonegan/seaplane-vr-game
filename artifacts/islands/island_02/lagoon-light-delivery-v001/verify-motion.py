"""Check actual packaged camera movement, not only issued commands."""
from pathlib import Path
import json,csv,math,hashlib
from PIL import Image
H=Path(__file__).parent;R=H.parents[3];out=R/'gates/journey-package/runtime-soft-light-motion-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert read(out/'result.json')['result']=='PACKAGED_CAMERA_CAPTURE_PASS'
plan=read(out/'review-plan.json');p=out/'User/Saved/Profiling/CSV'/(out.name+'.csv');data=list(csv.reader(p.open(newline='',encoding='utf-8-sig')));header=data[-2];rows=data[1:-2];assert len(rows)==600 and data[-1][:2]==['[HasHeaderRowAtEnd]','1']
cols=[header.index('View/'+k) for k in ['PosX','PosY','PosZ','ForwardX','ForwardY','ForwardZ']];matched=[];maxposition=0.;maxforward=0.
for row in rows:
 v=[float(row[i]) for i in cols];assert all(math.isfinite(x) for x in v)
 i=min(range(len(plan['poses'])),key=lambda i:sum((v[j]-plan['poses'][i]['position_cm'][j])**2 for j in range(3)));q=plan['poses'][i];err=max(abs(v[j]-q['position_cm'][j]) for j in range(3));assert err<.02,err;maxposition=max(maxposition,err)
 pitch,yaw,_=map(math.radians,q['rotation_deg']);direction=[math.cos(pitch)*math.cos(yaw),math.cos(pitch)*math.sin(yaw),math.sin(pitch)];err=max(abs(v[j+3]-direction[j]) for j in range(3));assert err<.001;maxforward=max(maxforward,err);matched.append(i)
assert max(matched)-min(matched)>=115 and len(set(matched))>=115
shots={}
for q in plan['views']:
 p=out/(q['name']+'.png')
 with Image.open(p) as im:assert im.size==(1600,900)
 shots[p.name]=sha(p)
record=dict(result='PACKAGED_SHORE_MOTION_VERIFIED',frames=600,actual_distinct_camera_poses=len(set(matched)),first_pose=min(matched),last_pose=max(matched),maximum_position_error_cm=maxposition,maximum_forward_component_error=maxforward,shots=shots,package_sha256=sha(R/'gates/journey-package/build-new-island-lagoon-light-1/package.json'),scope=plan['scope'],whole_goal_accepted=False)
(out/'motion-verified.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record))
