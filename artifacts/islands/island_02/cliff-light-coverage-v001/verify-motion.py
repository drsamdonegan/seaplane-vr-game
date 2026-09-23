from pathlib import Path
import json,csv,math,hashlib,re,sys
from PIL import Image
H=Path(__file__).parent;R=H.parents[3];kind=sys.argv[1];out=R/'gates/journey-package'/('runtime-aaa178-'+kind+'-movie-1')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
plan=read(out/'review-plan.json')
if (out/'result.json').exists():
 result=read(out/'result.json');assert result['result']=='UNCOOKED_MOVIE_CAPTURE_PASS' and result['exit_code']==0
else:
 result=read(out/'recovered-exit.json');assert kind=='trial' and result['result']=='EXIT_OBSERVED_AFTER_WATCHER_PATH_GUARD' and result['normal_exit_log'] and result['exit_code'] is None
 # This path verifies frame/pose evidence only. Native exit-code gate is unproven.
 assert result['camera_calls']==plan['expected_camera_calls']

data=list(csv.reader((out/'User/Saved/Profiling/CSV'/(out.name+'.csv')).open(newline='',encoding='utf-8-sig')));header=data[-2];rows=data[1:-2];assert len(rows)==plan['csv_frames'] and data[-1][:2]==['[HasHeaderRowAtEnd]','1'];assert header[:len(data[0])]==data[0]
cols=[header.index('View/'+k) for k in ['PosX','PosY','PosZ','ForwardX','ForwardY','ForwardZ']];matched=[];maxposition=0;maxforward=0
for row in rows:
 v=[float(row[j]) for j in cols];i=min(range(len(plan['poses'])),key=lambda i:sum((v[j]-plan['poses'][i]['position_cm'][j])**2 for j in range(3)));q=plan['poses'][i];error=max(abs(v[j]-q['position_cm'][j]) for j in range(3));assert error<.02,(i,error);maxposition=max(maxposition,error)
 pitch,yaw,_=map(math.radians,q['rotation_deg']);direction=[math.cos(pitch)*math.cos(yaw),math.cos(pitch)*math.sin(yaw),math.sin(pitch)];error=max(abs(v[j+3]-direction[j]) for j in range(3));assert error<.001;maxforward=max(maxforward,error);matched.append(i)
assert matched==sorted(matched) and set(matched)==set(range(len(plan['poses'])))
assert matched==[0]*5+list(range(len(plan['poses'])))+[len(plan['poses'])-1]*25,'Every intermediate pose must occupy exactly one consecutive rendered CSV row'
for name,item in plan['commands'].items():assert sha(out/'Binaries'/name)==item['sha256']
log=(out/'game.log').read_text(errors='replace');calls=[x for x in log.splitlines() if "Called 'SetInitialLocationAndRotation " in x];assert len(calls)==plan['expected_camera_calls'];native=[]
for line,q in zip(calls,[plan['poses'][0]]+plan['poses']):
 assert q['camera_command'].removeprefix('ke DebugCameraController ') in line and '(1 succeeded)' in line
 native.append(int(re.search(r'^\[[^\]]+\]\[\s*(\d+)\]',line)[1]))
# Frame tags may be delayed. Verify screenshot-name/command event ordering below.
# Some log frame tags repeat/jump while CSV records every pose once in adjacent
# rendered frames. Retain those tags; use the stronger per-frame CSV contract.
log_tag_deltas=[native[i+1]-native[i] for i in range(1,len(native)-1)]
frames=sorted((out/'User/Saved/Screenshots').rglob('MovieFrame*.png'));assert len(frames)==result['movie_frames'];indices=[int(p.stem.removeprefix('MovieFrame')) for p in frames];assert indices==list(range(len(frames)))
last_frame=int(re.findall(r'^\[[^\]]+\]\[\s*(\d+)\]',log,re.M)[-1])
events=[]
for line in log.splitlines():
 shot=re.search(r'Tracing Screenshot "MovieFrame(\d+)"',line)
 if shot:events.append(('shot',int(shot[1])))
 elif "Called 'SetInitialLocationAndRotation " in line:events.append(('pose',len([e for e in events if e[0]=='pose'])))
assert [v for k,v in events if k=='shot']==indices,'Every native PNG has one ordered screenshot event'
mapping=[]
for i,(kind2,v) in enumerate(events):
 if kind2=='pose' and v>0:
  assert events[i+1][0]=='shot','One rendered screenshot between every deferred motion command'
  mapping.append(events[i+1][1])
assert len(mapping)==len(plan['poses']) and mapping==list(range(mapping[0],mapping[0]+len(mapping)))
records=[]
for i,p in enumerate(frames):
 with Image.open(p) as im:assert im.size==(1600,900);im.verify()
 records.append(dict(index=i,path=str(p),sha256=sha(p),bytes=p.stat().st_size))
# Deferred commands execute after rendering (LaunchEngineLoop.cpp Tick_DeferredCommands).
# With one dump for each engine frame, the next rendered frame sees the new pose.
first=mapping[0];last=mapping[-1];assert last<len(frames)
r=dict(result='CONSECUTIVE_UNCOOKED_MOVIE_VERIFIED',kind=kind,all_movie_frames=len(frames),motion_frames=len(plan['poses']),first_motion_frame=first,last_motion_frame=last,fixed_fps=30,nominal_motion_seconds=len(plan['poses'])/30,actual_distinct_csv_poses=len(set(matched)),csv_rows=len(rows),maximum_position_error_cm=maxposition,maximum_forward_error=maxforward,actual_pose_indices=matched,package_sha256=plan['package_sha256'],frames=records,scope=plan['scope'],image_pose_scope='CSV proves every pose in monotonic order, one native camera command per engine frame. Consecutive MovieFrame indices0..last match every named screenshot event; uncooked startup can render before the engine loop. Frame mapping uses the next explicitly named screenshot event after each deferred pose command; all420 are consecutive. PNGs themselves have no camera metadata.',whole_goal_accepted=False)
r['native_exit_code']=result['exit_code'];r['native_exit_code_verified']=result['exit_code']==0;r['mapped_movie_indices']=mapping;r['last_log_frame_tag']=last_frame;r['log_frame_tags']=native;r['log_frame_tag_nonunit_steps']=sum(x!=1 for x in log_tag_deltas);r['per_frame_csv_sequence_exact']=True;r['log_timing_limitation']='Full ordered command strings/count match. Intermediate log frame tags are not used as a per-frame pose clock; they repeat/jump despite exact adjacent CSV poses.'
(H/(kind+'-verified.json')).write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k not in ('frames','actual_pose_indices','log_frame_tags','mapped_movie_indices')}))
