"""Native packaged debug-camera approach and orbit; no player/aircraft manipulation."""
from pathlib import Path
import json,math,subprocess
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
run='runtime-integrated-motion-1';out=R/'gates/journey-package'/run
storage=Path('D:/SeaplaneVR-Authoring/new-island/runtime')/run
assert not out.exists() and not storage.exists();storage.mkdir()
subprocess.run(['pwsh','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{out}' -Target '{storage}' | Out-Null"],check=True)
t=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text())['world_transform'];yaw=math.radians(t['yaw_deg'])
def world(v):
 x,y,z=v;return [t['location_cm'][0]+100*(x*math.cos(yaw)-y*math.sin(yaw)),t['location_cm'][1]+100*(x*math.sin(yaw)+y*math.cos(yaw)),t['location_cm'][2]+100*z]
commands=['log LogCsvProfiler Warning'];poses=[];shots=[]
def at(frame,command):commands.append('DEFER '*frame+command)
at(60,'ToggleDebugCamera');at(90,'r.GPUCsvStatsEnabled 1');at(100,'ke DebugCameraController ToggleDisplay')
for index,kind in enumerate(('approach','orbit')):
 start=400+index*1700
 for i in range(180):
  u=i/179
  if kind=='approach':p=[0,-65+270*u,2.6];q=[0,238,6]
  else:
   a=math.tau*u;p=[285*math.sin(a),165+285*math.cos(a),135];q=[0,165,20]
  wp=world(p);wq=world(q);d=[wq[j]-wp[j] for j in range(3)];rot=[math.degrees(math.atan2(d[2],math.hypot(*d[:2]))),math.degrees(math.atan2(d[1],d[0])),0]
  frame=start+8*i
  command='ke DebugCameraController SetInitialLocationAndRotation (X=%.6f,Y=%.6f,Z=%.6f) (Pitch=%.6f,Yaw=%.6f,Roll=0)'%(*wp,*rot[:2]);at(frame,command)
  poses.append(dict(kind=kind,index=i,frame=frame,position_cm=wp,rotation_deg=rot))
  if i%10==0 or i==179:
   name=f'{kind}-{i:03d}';at(frame+4,'SHOT SHOWUI filename='+str(out/(name+'.png')).replace('\\','/')+' -nosuffix');shots.append(dict(name=name,pose=poses[-1]))
 at(start+20,'csvprofile STARTFILE='+run+'-'+kind);at(start+40,'csvprofile FRAMES=1200')
at(3800,'QUIT');(out/'Binaries').mkdir();(out/'Binaries/commands.txt').write_text('\n'.join(commands)+'\n')
(out/'review-plan.json').write_text(json.dumps(dict(poses=poses,shots=shots,scope='Packaged monoscopic debug-camera sequence: 180 discrete poses per approach/orbit, 19 retained image samples per path. No player/aircraft/input changes, flown route, stereo or full temporal acceptance.'),indent=2)+'\n')
wrapper=(H/'capture-runtime.ps1').read_text().replace('$plan.views.Count','$plan.poses.Count').replace('$plan.views |','$plan.shots |')
(H/'capture-motion-runtime.ps1').write_text(wrapper,encoding='utf-8')
print(out)
