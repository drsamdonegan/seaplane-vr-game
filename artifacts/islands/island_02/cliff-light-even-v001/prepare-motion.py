"""Explicitly named native screenshots, one deferred camera pose per frame."""
from pathlib import Path
import json,hashlib,subprocess,math
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
s=read(H/'production-manifest.json');package_path=R/'gates/journey-package/build-home-island-refresh-2/package.json';package=read(package_path);assert package['result']=='PASS'
assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==s['map_sha256']
for p,d in s['packages'].items():assert sha(R/p)==d,p
run='runtime-aaa181-even-motion-1';out=R/'gates/journey-package'/run;storage=Path('D:/SeaplaneVR-Authoring/new-island/runtime')/run
assert not out.exists() and not storage.exists();storage.mkdir();subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{out}' -Target '{storage}' | Out-Null"],check=True)
(out/'Binaries').mkdir();(out/'Frames').mkdir();poses=[];count=180
def world(v):x,y,z=v;return [234000+100*(.8*x+.6*y),312000+100*(-.6*x+.8*y),100*z]
def mix(a,b,u):return [x+(y-x)*u for x,y in zip(a,b)]
for i in range(count):
 u=i/(count-1);local=mix([-20,212,2.6],[-12,208,2.6],u);target=mix([-65,170,9],[0,105,8],u*u*(3-2*u));p=world(local);aim=world(target);d=[aim[j]-p[j] for j in range(3)]
 rot=[math.degrees(math.atan2(d[2],math.hypot(d[0],d[1]))),math.degrees(math.atan2(d[1],d[0])),0];command='ke DebugCameraController SetInitialLocationAndRotation (X=%.6f,Y=%.6f,Z=%.6f) (Pitch=%.6f,Yaw=%.6f,Roll=0)'%(*p,*rot[:2])
 shot='SHOT filename='+str(out/'Frames'/f'Frame{i:05}.png').replace('\\','/')+' -nosuffix';poses.append(dict(index=i,position_cm=p,rotation_deg=rot,camera_command=command,screenshot_command=shot))
 lines=[command,shot]
 if i+1<count:lines.append('DEFER EXEC '+str(out/'Binaries'/f'step{i+1:04}.txt').replace('\\','/'))
 (out/'Binaries'/f'step{i:04}.txt').write_text('\n'.join(lines)+'\n')
commands=['log LogCsvProfiler Warning','csv.Benchmark 0']
def at(frame,text):commands.append('DEFER '*frame+text)
at(60,'ToggleDebugCamera');at(90,'r.GPUCsvStatsEnabled 1');at(110,'ke DebugCameraController ToggleDisplay');at(120,poses[0]['camera_command']);at(148,'csvprofile STARTFILE='+run);at(150,'csvprofile FRAMES=210');at(155,'EXEC '+str(out/'Binaries/step0000.txt').replace('\\','/'));at(380,'QUIT')
(out/'Binaries/commands.txt').write_text('\n'.join(commands)+'\n')
plan=dict(map='/Game/SeaplaneVR/Maps/L_IslandJourney_V1',run=run,poses=poses,expected_camera_calls=181,csv_frames=210,fixed_fps=30,package_path=str(package_path),package_sha256=sha(package_path),map_sha256=s['map_sha256'],commands={p.name:dict(sha256=sha(p)) for p in (out/'Binaries').glob('*.txt')},scope='Packaged monoscopic diagnostic camera; one explicitly named SHOT and pose per deferred frame at fixed1/30s simulation timestep. Offline capture is not real-time performance, flown input, stereo or user acceptance.')
(out/'review-plan.json').write_text(json.dumps(plan,indent=2)+'\n');print(run)
