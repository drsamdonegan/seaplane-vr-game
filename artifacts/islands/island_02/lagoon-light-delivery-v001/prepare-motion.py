"""Bounded packaged camera traverse; moves only Unreal's diagnostic camera."""
from pathlib import Path
import json,math,subprocess
H=Path(__file__).parent;R=H.parents[3];run='runtime-soft-light-motion-1';out=R/'gates/journey-package'/run;storage=Path('D:/SeaplaneVR-Authoring/new-island/runtime')/run
assert not out.exists() and not storage.exists();storage.mkdir();subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{out}' -Target '{storage}' | Out-Null"],check=True)
t=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text())['world_transform'];a=math.radians(t['yaw_deg'])
def world(v):
 x,y,z=v;return [t['location_cm'][0]+100*(x*math.cos(a)-y*math.sin(a)),t['location_cm'][1]+100*(x*math.sin(a)+y*math.cos(a)),t['location_cm'][2]+100*z]
q=json.loads((H.with_name('shore-delivery-v002')/'motion-config.json').read_text())['waterline'];cmd=['log LogCsvProfiler Warning','csv.Benchmark 0'];poses=[];shots=[]
def at(frame,text):cmd.append('DEFER '*frame+text)
at(60,'ToggleDebugCamera');at(90,'r.GPUCsvStatsEnabled 1');at(110,'ke DebugCameraController ToggleDisplay')
for i in range(121):
 u=i/120;p=world([q['first'][j]*(1-u)+q['last'][j]*u for j in range(3)]);aim=world(q['aim']);d=[aim[j]-p[j] for j in range(3)];rot=[math.degrees(math.atan2(d[2],math.hypot(d[0],d[1]))),math.degrees(math.atan2(d[1],d[0])),0]
 frame=120 if i==0 else 400+i*5
 c='ke DebugCameraController SetInitialLocationAndRotation (X=%.6f,Y=%.6f,Z=%.6f) (Pitch=%.6f,Yaw=%.6f,Roll=0)'%(*p,*rot[:2]);at(frame,c);poses.append(dict(frame=frame,position_cm=p,rotation_deg=rot))
 if i%8==0:
  name='motion%03d'%i;at((370 if i==0 else frame+3),'SHOT SHOWUI filename='+str(out/(name+'.png')).replace('\\','/')+' -nosuffix');shots.append(dict(name=name,pose_index=i,position_cm=p,rotation_deg=rot))
at(398,'csvprofile STARTFILE='+run);at(400,'csvprofile FRAMES=600');at(1070,'QUIT')
(out/'Binaries').mkdir();(out/'Binaries/commands.txt').write_text('\n'.join(cmd)+'\n')
(out/'review-plan.json').write_text(json.dumps(dict(views=shots,poses=poses,expected_camera_calls=len(poses),scope='Packaged diagnostic camera follows shore waterline in121small steps; sixteen actual native screenshots and600moving CSVframes. No player/aircraft moves, played arrival, stereo or continuous capture acceptance.'),indent=2))
p=H/'capture-motion.ps1';t=(H/'capture-runtime.ps1').read_text().replace('$successes -eq $plan.views.Count','$successes -eq $plan.expected_camera_calls').replace('expected_views=$plan.views.Count','expected_views=$plan.views.Count;expected_camera_calls=$plan.expected_camera_calls');p.write_text(t)
print(out)
