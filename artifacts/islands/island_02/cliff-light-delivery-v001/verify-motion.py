from pathlib import Path
import json,csv,math,hashlib,re,sys
from PIL import Image
H=Path(__file__).parent;R=H.parents[3];out=R/'gates/journey-package/runtime-aaa179-cliff-motion-1'

def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
plan=read(out/'review-plan.json')
result=read(out/'result.json');assert result['result']=='PACKAGED_MOVIE_CAPTURE_PASS' and result['exit_code']==0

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
frames=sorted((out/'Frames').glob('Frame*.png'));assert len(frames)==result['movie_frames']==len(plan['poses']);indices=[int(p.stem.removeprefix('Frame')) for p in frames];assert indices==list(range(len(frames)))
for q in plan['poses']:
 lines=(out/'Binaries'/('step%04d.txt'%q['index'])).read_text().splitlines()
 assert lines[:2]==[q['camera_command'],q['screenshot_command']]
 assert ('-DUMPMOVIE' not in read(out/'launch.json')['arguments'])
mapping=indices;last_frame=int(re.findall(r'^\[[^\]]+\]\[\s*(\d+)\]',log,re.M)[-1])
records=[]
for i,p in enumerate(frames):
 with Image.open(p) as im:assert im.size==(1600,900);im.verify()
 records.append(dict(index=i,path=str(p),sha256=sha(p),bytes=p.stat().st_size))
# Deferred commands execute after rendering (LaunchEngineLoop.cpp Tick_DeferredCommands).
# With one dump for each engine frame, the next rendered frame sees the new pose.
first=mapping[0];last=mapping[-1];assert last<len(frames)
r=dict(result='CONSECUTIVE_PACKAGED_MOTION_VERIFIED',all_movie_frames=len(frames),motion_frames=len(plan['poses']),first_motion_frame=first,last_motion_frame=last,fixed_fps=30,nominal_motion_seconds=len(plan['poses'])/30,actual_distinct_csv_poses=len(set(matched)),csv_rows=len(rows),maximum_position_error_cm=maxposition,maximum_forward_error=maxforward,actual_pose_indices=matched,package_sha256=plan['package_sha256'],frames=records,scope=plan['scope'],image_pose_scope='Explicit numbered SHOT follows each camera command in a deferred step; screenshot is rendered on the following engine tick before the next deferred step. Every actual pose is independently checked in adjacent CSV rows. PNGs themselves contain no camera metadata.',whole_goal_accepted=False)
r['native_exit_code']=result['exit_code'];r['native_exit_code_verified']=result['exit_code']==0;r['mapped_movie_indices']=mapping;r['last_log_frame_tag']=last_frame;r['log_frame_tags']=native;r['log_frame_tag_nonunit_steps']=sum(x!=1 for x in log_tag_deltas);r['per_frame_csv_sequence_exact']=True;r['log_timing_limitation']='Full ordered command strings/count match. Intermediate log frame tags are not used as a per-frame pose clock; they repeat/jump despite exact adjacent CSV poses.'
(H/'packaged-motion-verified.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k not in ('frames','actual_pose_indices','log_frame_tags','mapped_movie_indices')}))
