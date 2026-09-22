"""Fresh-process packaged readiness observation; no authored scene or settings changes."""
from pathlib import Path
import json, math, subprocess, hashlib
H=Path(__file__).parent; R=H.parents[3]
def read(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,data): p.write_text(json.dumps(data,indent=2)+'\n')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
b=read(H.with_name('arch-relief-v001')/'baseline.json')
b.update(parent=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(), previous_turn='PROGRESS: AAA113 rejected continuous submerged relief after native comparisons; production restored.', hypothesis='A fresh packaged process may show transient low-detail textures at startup or first lagoon visibility; compare early and settled frames before changing anything.')
write(H/'baseline.json',b)
run='runtime-startup-readiness-1'; out=R/'gates/journey-package'/run
storage=Path('D:/SeaplaneVR-Authoring/new-island/runtime')/run
assert not out.exists() and not storage.exists()
storage.mkdir(parents=True)
subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{out}' -Target '{storage}' | Out-Null"],check=True)
commands=['log LogCsvProfiler Warning','r.GPUCsvStatsEnabled 1','csvprofile STARTFILE='+run,'csvprofile FRAMES=1500']; shots=[]; poses=[]
def at(frame,command): commands.append('DEFER '*frame+command)
def shot(frame,name):
 at(frame,'SHOT SHOWUI filename='+str(out/(name+'.png')).replace('\\','/')+' -nosuffix')
 shots.append(dict(name=name,scheduled_frame=frame))
for frame in (8,30,65):shot(frame,'home-'+str(frame))
at(75,'ToggleDebugCamera'); at(76,'ke DebugCameraController ToggleDisplay')
views=read(H.with_name('entrance-review-v001')/'views.json')
def pose(frame,name):
 v=views[name]
 def world(v):
  x,y,z=v; return [234000+100*(.8*x+.6*y),312000+100*(-.6*x+.8*y),100*z]
 p=world(v['position']);q=world(v['target']);d=[q[i]-p[i] for i in range(3)]
 rot=[math.degrees(math.atan2(d[2],math.hypot(d[0],d[1]))),math.degrees(math.atan2(d[1],d[0])),0]
 at(frame,'ke DebugCameraController SetInitialLocationAndRotation (X=%.6f,Y=%.6f,Z=%.6f) (Pitch=%.6f,Yaw=%.6f,Roll=0)'%(*p,*rot[:2]))
 poses.append(dict(name=name,scheduled_frame=frame,position_cm=p,rotation_deg=rot))
 for delta in (1,8,30,120,400):shot(frame+delta,name+'-'+str(delta))
pose(90,'match_roof');pose(650,'shore_float')
at(1550,'QUIT')
(out/'Binaries').mkdir(); (out/'Binaries/commands.txt').write_text('\n'.join(commands)+'\n')
plan=dict(run=run,build='new-island-entrance-light-1',shots=shots,views=poses,csv_frames=1500,scope='Fresh process with ordinary streaming and new per-run user directory. Normal initial player camera followed by two diagnostic debug-camera teleports. Not a flown arrival, clean performance benchmark, cold operating-system/driver cache test, or VR acceptance. No force-residency, cache flush, mip changes or synchronous streaming inspection commands.',package_manifest_sha256=sha(R/'gates/journey-package/build-new-island-entrance-light-1/package.json'))
write(out/'review-plan.json',plan);write(H/'review-plan.json',plan)
capture=(H.with_name('entrance-review-v001')/'capture-runtime.ps1').read_text()
capture=capture.replace('$plan.views | ForEach-Object','$plan.shots | ForEach-Object')
(H/'capture-runtime.ps1').write_text(capture)
print(out)
