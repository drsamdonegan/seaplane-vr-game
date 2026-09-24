"""Chain small native EXEC batches to avoid hundreds of pending DEFER commands."""
from pathlib import Path
import json,subprocess
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
run='runtime-coastal-envelope-motion-1';out=R/'gates/journey-package'/run
storage=Path('D:/SeaplaneVR-Authoring/new-island/runtime')/run
assert not out.exists() and not storage.exists();storage.mkdir()
subprocess.run(['pwsh','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{out}' -Target '{storage}' | Out-Null"],check=True)
plan=json.loads((out.with_name('runtime-integrated-motion-2')/'review-plan.json').read_text());b=out/'Binaries';b.mkdir()
def defer(frames,command):return 'DEFER '*frames+command
def execfile(name):return 'EXEC '+str(b/name).replace('\\','/')
root=['log LogCsvProfiler Warning',defer(60,'ToggleDebugCamera'),defer(90,'r.GPUCsvStatsEnabled 1'),defer(100,'ke DebugCameraController ToggleDisplay'),defer(400,execfile('pose-000.txt'))]
(b/'commands.txt').write_text('\n'.join(root)+'\n')
for index,p in enumerate(plan['poses']):
 lines=['ke DebugCameraController SetInitialLocationAndRotation (X=%.6f,Y=%.6f,Z=%.6f) (Pitch=%.6f,Yaw=%.6f,Roll=0)'%(*p['position_cm'],*p['rotation_deg'][:2])]
 if p['index']==3:lines.append('csvprofile STARTFILE='+run+'-'+p['kind'])
 if p['index']==5:lines.append('csvprofile FRAMES=1200')
 for shot in plan['shots']:
  if shot['pose']['kind']==p['kind'] and shot['pose']['index']==p['index']:lines.append(defer(4,'SHOT SHOWUI filename='+str(out/(shot['name']+'.png')).replace('\\','/')+' -nosuffix'))
 if index+1<len(plan['poses']):lines.append(defer(270 if p['index']==179 else 8,execfile(f'pose-{index+1:03d}.txt')))
 else:lines.append(defer(100,'QUIT'))
 (b/f'pose-{index:03d}.txt').write_text('\n'.join(lines)+'\n')
plan['scope']='Packaged monoscopic debug-camera sequence:180discrete poses per approach/orbit and19image samples each. Chained small EXEC batches keep only a few deferred commands pending. No player/aircraft/input changes, flown route, stereo or full temporal acceptance.'
plan['scheduling']='Pose order and per-path index authoritative; original nominal frame fields are planning values. Native CSV positions/directions validate actual progression.'
(out/'review-plan.json').write_text(json.dumps(plan,indent=2)+'\n');print(out)
