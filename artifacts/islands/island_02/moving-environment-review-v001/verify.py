"""Verify every recorded native pose and capture without dropping slow frames."""
from pathlib import Path
import json,csv,math,hashlib,statistics
csv.field_size_limit(10_000_000) # Native profiler stores long deferred-command events.
from PIL import Image
H=Path(__file__).parent;R=H.parents[3];out=R/'gates/journey-package/runtime-aaa153-motion-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
terminal=read(out/'terminal-failure.json')
assert terminal['result']=='OWNED_DEADLINE_FAILURE' and terminal['process_closed'] is True
plan=read(out/'review-plan.json');assert 'csv.Benchmark = "false"' in (out/'game.log').read_text(encoding='utf-8-sig')
groups=[]
for group in plan['groups']:
 p=out/'User/Saved/Profiling/CSV'/group['csv_name'];data=list(csv.reader(p.open(newline='',encoding='utf-8-sig')));header=data[-2];rows=data[1:-2];assert len(rows)==group['csv_frames'] and data[-1][:2]==['[HasHeaderRowAtEnd]','1'];assert header[:len(data[0])]==data[0]
 cols=[header.index('View/'+k) for k in ['PosX','PosY','PosZ','ForwardX','ForwardY','ForwardZ']];matched=[];maxposition=0.;maxforward=0.;previous=0;actual=[]
 for row in rows:
  v=[float(row[i]) for i in cols];assert all(math.isfinite(x) for x in v)
  candidates=[q for q in group['poses'] if q['index']>=previous and max(abs(v[j]-q['position_cm'][j]) for j in range(3))<.02]
  assert candidates,(group['name'],len(matched),previous,v[:3]);q=candidates[0];i=q['index'];err=max(abs(v[j]-q['position_cm'][j]) for j in range(3));maxposition=max(maxposition,err)
  pitch,yaw,_=map(math.radians,q['rotation_deg']);direction=[math.cos(pitch)*math.cos(yaw),math.cos(pitch)*math.sin(yaw),math.sin(pitch)];err=max(abs(v[j+3]-direction[j]) for j in range(3));assert err<.001;maxforward=max(maxforward,err);matched.append(i);previous=i;actual.append(v)
 assert set(matched)==set(range(len(group['poses']))),(group['name'],sorted(set(range(len(group['poses'])))-set(matched)))
 timing={}
 for key in ['FrameTime','GameThreadTime','RenderThreadTime','GPUTime','GPUMem/LocalUsedMB','PhysicalUsedMB','TextureStreaming/DesiredDataLoadedPercent']:
  col=header.index(key);values=[float(row[col]) for row in rows];assert all(math.isfinite(v) for v in values);ordered=sorted(values);timing[key]=dict(median=statistics.median(values),p95=ordered[math.ceil(.95*len(values))-1],maximum=max(values),minimum=min(values))
 metadata=data[-1];assert metadata[metadata.index('[systemresolution.resx]')+1]=='1600' and metadata[metadata.index('[systemresolution.resy]')+1]=='900'
 groups.append(dict(name=group['name'],frames=len(rows),planned_poses_observed=len(set(matched)),first_pose=min(matched),last_pose=max(matched),maximum_position_error_cm=maxposition,maximum_forward_component_error=maxforward,csv_sha256=sha(p),instrumented_statistics=timing))
 (H/(group['name']+'-actual-pose-indices.json')).write_text(json.dumps(matched)+'\n')
shots={}
for shot in plan['views']:
 p=out/(shot['name']+'.png')
 with Image.open(p) as im:assert im.size==(1600,900)
 shots[p.name]=sha(p)
assert len(shots)==302
record=dict(result='RETAINED_POSES_AND_IMAGES_VERIFIED_FROM_FAILED_RUN',capture_run_result=terminal['result'],clean_exit=False,camera_call_log_verification=False,groups=groups,shots=shots,package_sha256=sha(R/'gates/journey-package/build-new-island-lagoon-light-1/package.json'),scope=plan['scope'],closed_orbit_note='Orbit visits121planned samples; starting and closing positions coincide, giving120distinct spatial poses. Monotonic native pose order distinguishes final return.',timing_limit='Captures and deferred camera commands perturb frame/CPU timings. All raw frames retained; not a clean frame-pacing/performance or headset test. Run stopped by owned 300-second deadline; no clean shutdown or native-call log pass. Actual camera poses independently verified from complete native CSV data.',whole_goal_accepted=False)
(out/'motion-verified.json').write_text(json.dumps(record,indent=2)+'\n');(H/'motion-verified.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps({k:record[k] for k in ['result','groups','closed_orbit_note','timing_limit']},indent=2))
