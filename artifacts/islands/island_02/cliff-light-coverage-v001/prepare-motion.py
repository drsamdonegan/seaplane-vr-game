"""Continuous per-frame native camera sequence; UE DUMPMOVIE records each rendered frame."""
from pathlib import Path
import json,hashlib,subprocess,math,sys
H=Path(__file__).parent;R=H.parents[3];P=H.with_name('beach-delivery-v001');kind=sys.argv[1];assert kind in ('control','trial')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
b=read(H/'baseline.json');s=b['saved'];package=read(Path(s['package']));assert sha(Path(s['package']))==s['package_sha256'];assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==s['map_sha256']
for p,d in s['packages'].items():assert sha(R/p)==d,p
for row in b['selectors']:assert sha(Path(row['config']))==row['after_sha256']
run='runtime-aaa178-'+kind+'-movie-1';out=R/'gates/journey-package'/run;storage=Path('D:/SeaplaneVR-Authoring/new-island/runtime')/run;assert not out.exists() and not storage.exists();storage.mkdir();subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{out}' -Target '{storage}' | Out-Null"],check=True);(out/'Binaries').mkdir()
count=420;poses=[]
def world(v):x,y,z=v;return [234000+100*(.8*x+.6*y),312000+100*(-.6*x+.8*y),100*z]
def mix(a,b,u):return [x+(y-x)*u for x,y in zip(a,b)]
for i in range(count):
 u=i/(count-1);local=mix([-20,212,2.6],[-12,208,2.6],u);target=mix([-65,170,9],[0,105,8],u*u*(3-2*u))
 p=world(local);aim=world(target);d=[aim[j]-p[j] for j in range(3)];rot=[math.degrees(math.atan2(d[2],math.hypot(d[0],d[1]))),math.degrees(math.atan2(d[1],d[0])),0];command='ke DebugCameraController SetInitialLocationAndRotation (X=%.6f,Y=%.6f,Z=%.6f) (Pitch=%.6f,Yaw=%.6f,Roll=0)'%(*p,*rot[:2]);poses.append(dict(index=i,position_cm=p,rotation_deg=rot,local_m=local,target_local_m=target,camera_command=command))
 lines=[command]
 if i+1<count:lines.append('DEFER EXEC '+str(out/'Binaries'/f'step{i+1:04}.txt').replace('\\','/'))
 (out/'Binaries'/f'step{i:04}.txt').write_text('\n'.join(lines)+'\n')
commands=['log LogCsvProfiler Warning','csv.Benchmark 0']
def at(frame,text):commands.append('DEFER '*frame+text)
at(60,'ToggleDebugCamera');at(90,'r.GPUCsvStatsEnabled 1');at(110,'ke DebugCameraController ToggleDisplay');at(120,poses[0]['camera_command']);at(148,'csvprofile STARTFILE='+run);at(150,'csvprofile FRAMES='+str(count+30));at(155,'EXEC '+str(out/'Binaries/step0000.txt').replace('\\','/'));at(200+count,'QUIT');(out/'Binaries/commands.txt').write_text('\n'.join(commands)+'\n')
plan=dict(map=read(H/'review-map.json')['map'] if kind=='trial' else '/Game/SeaplaneVR/Maps/L_IslandJourney_V1',review_map=read(H/'review-map.json'),kind=kind,run=run,poses=poses,expected_camera_calls=count+1,csv_frames=count+30,fixed_fps=30,camera_step_frames=1,nominal_motion_seconds=(count-1)/30,package_path=s['package'],package_sha256=s['package_sha256'],map_sha256=s['map_sha256'],commands={p.name:dict(bytes=p.stat().st_size,sha256=sha(p)) for p in (out/'Binaries').glob('*.txt')},scope='Uncooked standalone Unreal monoscopic diagnostic camera with one pose per rendered frame and fixed1/30s simulation timestep. DUMPMOVIE captures every rendered viewport frame. Production map versus separate saved coverage review map. Offline capture wall time is not game performance or actual flight/taxi; no stereo/user acceptance.')
(out/'review-plan.json').write_text(json.dumps(plan,indent=2)+'\n');(H/(kind+'-plan.json')).write_text(json.dumps(plan,indent=2)+'\n');print(run)
