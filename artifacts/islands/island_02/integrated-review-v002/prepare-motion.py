"""Short current-package glide with a bounded rolling EXEC queue."""
from pathlib import Path
import json,math,hashlib,subprocess,sys
H=Path(__file__).parent;R=H.parents[3];P=H.with_name('water-facet-delivery-v001');kind=sys.argv[1];assert kind in ('approach','orbit');run='runtime-aaa162-'+kind+'-motion-'+('2' if kind=='approach' else '1');out=R/'gates/journey-package'/run;storage=Path('D:/SeaplaneVR-Authoring/new-island/runtime')/run
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
b=read(H/'baseline.json');package_path=Path(b['saved']['package']);package=read(package_path);assert sha(package_path)==b['saved']['package_sha256']
assert not out.exists() and not storage.exists();storage.mkdir();subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{out}' -Target '{storage}' | Out-Null"],check=True);(out/'Binaries').mkdir()
t=read(H.with_name('massing-v035')/'runtime-config.json')['world_transform'];angle=math.radians(t['yaw_deg'])
def world(v):
 x,y,z=v;return [t['location_cm'][0]+100*(x*math.cos(angle)-y*math.sin(angle)),t['location_cm'][1]+100*(x*math.sin(angle)+y*math.cos(angle)),t['location_cm'][2]+100*z]
poses=[];shots=[]
for i in range(121):
 u=i/120
 if kind=='approach':
  if i<=50:
   phase=i/50;phase=phase*phase*(3-2*phase);local=[25*(1-phase),-155+163*phase,32-29.4*phase]
  else:local=[0,8+135*(i-50)/70,2.6]
  target=[0,225,9]
 else:
  phase=-math.pi/2+2*math.pi*i/121;local=[300*math.cos(phase),160+300*math.sin(phase),170];target=[0,160,22]
 p=world(local);aim=world(target);d=[aim[j]-p[j] for j in range(3)];rot=[math.degrees(math.atan2(d[2],math.hypot(d[0],d[1]))),math.degrees(math.atan2(d[1],d[0])),0]
 c='ke DebugCameraController SetInitialLocationAndRotation (X=%.6f,Y=%.6f,Z=%.6f) (Pitch=%.6f,Yaw=%.6f,Roll=0)'%(*p,*rot[:2]);name=f'glide{i:03d}'
 poses.append(dict(index=i,position_cm=p,rotation_deg=rot,local_m=local,camera_command=c))
 shots.append(dict(name=name,pose_index=i,position_cm=p,rotation_deg=rot))
 lines=[c,'DEFER '*2+'SHOT SHOWUI filename='+str(out/(name+'.png')).replace('\\','/')+' -nosuffix']
 if i<120:lines.append('DEFER '*5+'EXEC '+str(out/'Binaries'/f'step{i+1:03d}.txt').replace('\\','/'))
 (out/'Binaries'/f'step{i:03d}.txt').write_text('\n'.join(lines)+'\n')
cmd=['log LogCsvProfiler Warning','csv.Benchmark 0','t.MaxFPS 30']
def at(frame,text):cmd.append('DEFER '*frame+text)
at(60,'ToggleDebugCamera');at(90,'r.GPUCsvStatsEnabled 1');at(110,'ke DebugCameraController ToggleDisplay');at(120,poses[0]['camera_command']);at(398,'csvprofile STARTFILE='+run);at(400,'csvprofile FRAMES=660');at(402,'EXEC '+str(out/'Binaries/step000.txt').replace('\\','/'));at(1120,'QUIT')
(out/'Binaries/commands.txt').write_text('\n'.join(cmd)+'\n')
plan=dict(views=shots,poses=poses,expected_camera_calls=122,csv_frames=660,target_fps_cap=30,nominal_camera_step_frames=5,nominal_glide_seconds=20,queue_design='Startup has8deferred commands. Each of121step files contains one camera command, one screenshot after2frames and at most one next EXEC after5frames. No preloaded302pose command backlog.',commands={p.name:dict(bytes=p.stat().st_size,sha256=sha(p)) for p in (out/'Binaries').glob('*.txt')},scope='Current packaged mono diagnostic '+kind+' camera sequence.121native sampled images/660CSVrows. Approach descends offshore then follows arch axis; orbit covers357.025degrees at300m radius/170m height. Camera only, no aircraft movement, no played route or collision clearance proof. Capped30fps; screenshot stalls lengthen duration; not continuous footage or performance/stereo acceptance.')
(out/'review-plan.json').write_text(json.dumps(plan,indent=2)+'\n');(H/(kind+'-review-plan.json')).write_text(json.dumps(plan,indent=2)+'\n')
print(json.dumps(dict(run=str(out),poses=121,commands_bytes=sum(v['bytes'] for v in plan['commands'].values()),archive_files_verified=len(package['package_files']))))
