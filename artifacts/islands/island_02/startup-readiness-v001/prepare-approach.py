"""Visibility lead-in separates abrupt teleport streaming from an approach proxy."""
from pathlib import Path
import json,math,subprocess
H=Path(__file__).parent;R=H.parents[3]
run='runtime-readiness-approach-1';out=R/'gates/journey-package'/run
storage=Path('D:/SeaplaneVR-Authoring/new-island/runtime')/run
assert not out.exists() and not storage.exists()
storage.mkdir(parents=True)
subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{out}' -Target '{storage}' | Out-Null"],check=True)
commands=['log LogCsvProfiler Warning','r.GPUCsvStatsEnabled 1','t.MaxFPS 60','csvprofile STARTFILE='+run,'csvprofile FRAMES=6120'];poses=[];shots=[]
def at(f,c):commands.append('DEFER '*f+c)
def world(v):
 x,y,z=v;return [234000+100*(.8*x+.6*y),312000+100*(-.6*x+.8*y),100*z]
def pose(frame,name,p,q):
 d=[q[i]-p[i] for i in range(3)];rot=[math.degrees(math.atan2(d[2],math.hypot(d[0],d[1]))),math.degrees(math.atan2(d[1],d[0])),0]
 at(frame,'ke DebugCameraController SetInitialLocationAndRotation (X=%.6f,Y=%.6f,Z=%.6f) (Pitch=%.6f,Yaw=%.6f,Roll=0)'%(*p,*rot[:2]))
 poses.append(dict(name=name,scheduled_frame=frame,position_cm=p,rotation_deg=rot))
def shot(frame,name):
 at(frame,'SHOT SHOWUI filename='+str(out/(name+'.png')).replace('\\','/')+' -nosuffix');shots.append(dict(name=name,scheduled_frame=frame))
at(60,'ToggleDebugCamera');at(61,'ke DebugCameraController ToggleDisplay')
start=[6000,-15500,9000];end=world([0,-250,2.6]);target=world([0,225,9])
for i in range(121):
 f=90+30*i;t=i/120;p=[start[j]+t*(end[j]-start[j]) for j in range(3)]
 pose(f,'offshore-'+str(i),p,target)
 if i in (0,90,115,120):shot(f+8,'offshore-'+str(i))
for i in range(1,61):
 f=3690+30*i;y=-250+310*i/60
 pose(f,'taxi-'+str(i) if i<60 else 'match_roof',world([0,y,2.6]),target)
 if i in (30,50):shot(f+8,'taxi-'+str(i))
for delta in (1,8,30,120,400):shot(5490+delta,'match_roof-'+str(delta))
at(6170,'QUIT');(out/'Binaries').mkdir();(out/'Binaries/commands.txt').write_text('\n'.join(commands)+'\n')
plan=dict(run=run,build='new-island-entrance-light-1',shots=shots,views=poses,telemetry_poses=[poses[-1]],csv_frames=6120,scope='Fresh-process packaged debug camera with 181 poses, half-second nominal steps, 60fps cap; approximately 60-second home-to-offshore and 30-second entrance visibility lead-in. Camera proxy only, not controlled flight/landing/taxi or continuous motion/stereo/performance acceptance. No force-residency or asset changes.')
for p in (out/'review-plan.json',H/'approach-plan.json'):p.write_text(json.dumps(plan,indent=2)+'\n')
print(out)
