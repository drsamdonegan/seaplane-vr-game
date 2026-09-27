"""Native packaged arch, elevated seam and home views; no player movement."""
from pathlib import Path
import json,subprocess
H=Path(__file__).parent;R=H.parents[3]
run='runtime-aaa182-sky-review-1';out=R/'gates/journey-package'/run
storage=Path('D:/SeaplaneVR-Authoring/new-island/runtime')/run
assert not out.exists() and not storage.exists();storage.mkdir()
subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{out}' -Target '{storage}' | Out-Null"],check=True)
old=json.loads((R/'gates/journey-package/runtime-home-refresh-review-1/review-plan.json').read_text())
views=[v for v in old['views'] if v['name'] in ('arch','home_water')]
sky=json.loads(json.dumps(next(v for v in views if v['name']=='arch')))
sky['name']='sky';sky['rotation_deg'][0]+=14;views.insert(1,sky)
commands=['log LogCsvProfiler Warning','csv.Benchmark 0']
def at(frame,command):commands.append('DEFER '*frame+command)
at(60,'ToggleDebugCamera');at(90,'r.GPUCsvStatsEnabled 1')
for i,v in enumerate(views):
 name=v['name'];p=v['position_cm'];rot=v['rotation_deg'];frame=120+i*1000
 command='ke DebugCameraController SetInitialLocationAndRotation (X=%.6f,Y=%.6f,Z=%.6f) (Pitch=%.6f,Yaw=%.6f,Roll=0)'%(*p,*rot[:2]);v['camera_command']=command
 at(frame,command);at(frame+210,'SHOT SHOWUI filename='+str(out/(name+'-camera-proof.png')).replace('\\','/')+' -nosuffix')
 at(frame+220,'ke DebugCameraController ToggleDisplay');at(frame+240,'SHOT SHOWUI filename='+str(out/(name+'.png')).replace('\\','/')+' -nosuffix')
 at(frame+260,'csvprofile STARTFILE='+run+'-'+name);at(frame+280,'csvprofile FRAMES=600');at(frame+960,'ke DebugCameraController ToggleDisplay')
at(120+len(views)*1000,'QUIT');(out/'Binaries').mkdir();(out/'Binaries/commands.txt').write_text('\n'.join(commands)+'\n')
(out/'review-plan.json').write_text(json.dumps(dict(views=views,scope='Packaged mono debug camera. Actual poses verified in CSV; no input-driven route or headset acceptance.'),indent=2)+'\n')
print(run)
