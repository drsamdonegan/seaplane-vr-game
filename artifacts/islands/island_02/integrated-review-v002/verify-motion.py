"""Verify actual camera traversal and keep every moving CSV row and native image."""
from pathlib import Path
import json,csv,math,hashlib,re,datetime,sys
from PIL import Image
H=Path(__file__).parent;R=H.parents[3];kind=sys.argv[1];assert kind in ('approach','orbit');out=R/'gates/journey-package'/('runtime-aaa162-'+kind+'-motion-'+('2' if kind=='approach' else '1'))
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
result=read(out/'result.json');assert result['result']=='PACKAGED_CAMERA_CAPTURE_PASS' and result['exit_code']==0
plan=read(out/'review-plan.json');p=out/'User/Saved/Profiling/CSV'/(out.name+'.csv');data=list(csv.reader(p.open(newline='',encoding='utf-8-sig')));header=data[-2];rows=data[1:-2];assert len(rows)==660 and data[-1][:2]==['[HasHeaderRowAtEnd]','1'];assert header[:len(data[0])]==data[0]
cols=[header.index('View/'+k) for k in ['PosX','PosY','PosZ','ForwardX','ForwardY','ForwardZ']];matched=[];maxposition=0.;maxforward=0.
for row in rows:
 v=[float(row[i]) for i in cols];assert all(math.isfinite(x) for x in v)
 i=min(range(len(plan['poses'])),key=lambda i:sum((v[j]-plan['poses'][i]['position_cm'][j])**2 for j in range(3)));q=plan['poses'][i];err=max(abs(v[j]-q['position_cm'][j]) for j in range(3));assert err<.02,err;maxposition=max(maxposition,err)
 pitch,yaw,_=map(math.radians,q['rotation_deg']);direction=[math.cos(pitch)*math.cos(yaw),math.cos(pitch)*math.sin(yaw),math.sin(pitch)];err=max(abs(v[j+3]-direction[j]) for j in range(3));assert err<.001;maxforward=max(maxforward,err);matched.append(i)
assert matched==sorted(matched) and set(matched)==set(range(121));assert min(matched)==0 and max(matched)==120
for name,item in plan['commands'].items():assert sha(out/'Binaries'/name)==item['sha256']
log=(out/'game.log').read_text(errors='replace');calls=[line for line in log.splitlines() if "Called 'SetInitialLocationAndRotation " in line];assert len(calls)==122
times=[]
for line,pose in zip(calls,[plan['poses'][0]]+plan['poses']):
 assert pose['camera_command'].removeprefix('ke DebugCameraController ') in line and '(1 succeeded)' in line
 times.append(datetime.datetime.strptime(re.search(r'^\[([^\]]+)\]',line)[1],'%Y.%m.%d-%H.%M.%S:%f').timestamp())
times=times[1:];gaps=[times[i+1]-times[i] for i in range(120)];assert min(gaps)>0
shots={}
for q in plan['views']:
 p=out/(q['name']+'.png')
 with Image.open(p) as im:assert im.size==(1600,900)
 shots[p.name]=dict(sha256=sha(p),bytes=p.stat().st_size,mtime_ns=p.stat().st_mtime_ns)
record=dict(result='PACKAGED_LOW_GLIDE_VERIFIED',frames=660,actual_distinct_camera_poses=121,first_pose=0,last_pose=120,maximum_position_error_cm=maxposition,maximum_forward_component_error=maxforward,native_camera_elapsed_seconds=times[-1]-times[0],native_camera_gaps_seconds=gaps,maximum_native_camera_gap_seconds=max(gaps),shots=shots,csv_sha256=sha(out/'User/Saved/Profiling/CSV'/(out.name+'.csv')),package_sha256=read(H/'baseline.json')['package_sha256'],scope=plan['scope'],image_pose_scope='CSV proves actual camera sequence. Screenshots requested2frames after each pose and before the5frame next step; PNGs have no embedded camera metadata. Actual original image review supplements this command/CSV evidence.',whole_goal_accepted=False)
(H/(kind+'-motion-verified.json')).write_text(json.dumps(record,indent=2)+'\n');(H/(kind+'-actual-pose-indices.json')).write_text(json.dumps(matched)+'\n');print(json.dumps({k:v for k,v in record.items() if k not in ('shots','native_camera_gaps_seconds')}))
