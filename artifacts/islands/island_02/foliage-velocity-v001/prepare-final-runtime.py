"""Fresh-package settings, startup and actual-view verification without a velocity override."""
from pathlib import Path
import hashlib,json,subprocess
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
RUN='runtime-aaa191-velocity-delivery-1';OUT=R/'gates/journey-package'/RUN
STORE=Path('D:/SeaplaneVR-Authoring/new-island/runtime')/RUN
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert read(H/'island-cook-verification.json')['result']=='CONFIG_ONLY_COOK_DEPENDENCIES_VERIFIED'
receipt=R/'gates/journey-package/build-new-island-velocity-1/package.json';package=read(receipt)
assert package['result']=='PASS'
assert not OUT.exists() and not STORE.exists();STORE.mkdir()
subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{OUT}' -Target '{STORE}' | Out-Null"],check=True)
(OUT/'Binaries').mkdir();(OUT/'Frames').mkdir()
original=read(H/'package-plan.json');home=[original['views'][i]['pose'] for i in [0,3]]
sky=read(R/'gates/journey-package/runtime-aaa182-sky-review-1/review-plan.json')
arch=next(x for x in sky['views'] if x['name']=='arch')
commands=['log LogCsvProfiler Warning','csv.Benchmark 0'];views=[]
def at(f,c):commands.append('DEFER '*f+c)
for q in original['queries']:at(50,q)
at(60,'ToggleDebugCamera');at(90,'r.GPUCsvStatsEnabled 1');at(110,'ke DebugCameraController ToggleDisplay')
for name,pose in [('home_lagoon',home[0]),('home_approach',home[1]),('island02_arch',arch)]:
    start=120+len(views)*900;csvname=RUN+'-'+name
    at(start,pose['camera_command']);at(start+230,'r.Velocity.EnableVertexDeformation')
    at(start+238,'csvprofile STARTFILE='+csvname);at(start+240,'csvprofile FRAMES=600')
    at(start+860,'SHOT filename='+(OUT/'Frames'/(name+'.png')).as_posix()+' -nosuffix')
    views.append(dict(name=name,pose=pose,csv=csvname+'.csv',csv_frames=600))
at(2820,'r.Velocity.EnableVertexDeformation');at(2825,'QUIT')
file=OUT/'Binaries/commands.txt';file.write_text('\n'.join(commands)+'\n')
assert all(not c.startswith('r.Velocity.EnableVertexDeformation ') for c in [s.replace('DEFER ','') for s in commands])
plan=dict(run=RUN,views=views,queries=original['queries'],commands_sha256=sha(file),
    package_receipt=str(receipt),package_sha256=sha(receipt),
    scope='Fresh final package; configuration must supply deformation velocity0 at startup, with no runtime override. Three verified mono1600x900 views, 600CSVframes each afterwarmup; focused startup/render regression, not input-driven flight/headset acceptance.')
(OUT/'review-plan.json').write_text(json.dumps(plan,indent=2)+'\n')
launcher=(H/'launch-package.ps1').read_text().replace('runtime-aaa191-foliage-velocity-1',RUN)
needle="$process=Start-Process -FilePath $old.executable"
launcher=launcher.replace(needle,"$old.executable='"+(Path(package['archive'])/'SeaplaneVR/Binaries/Win64/SeaplaneVR.exe').as_posix()+"'\n"+needle)
(H/'launch-final-runtime.ps1').write_text(launcher)
print(RUN)
