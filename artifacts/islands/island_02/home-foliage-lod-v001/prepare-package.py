"""Bounded current-package GPU profiles with independently recorded camera CSVs."""
from pathlib import Path
import json,hashlib,subprocess
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
OUT=R/'gates/journey-package/runtime-aaa189-foliage-profile-1';STORE=Path('D:/SeaplaneVR-Authoring/new-island/runtime/runtime-aaa189-foliage-profile-1')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert not OUT.exists() and not STORE.exists();STORE.mkdir();subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{OUT}' -Target '{STORE}' | Out-Null"],check=True)
for n in ['Binaries','Frames']: (OUT/n).mkdir()
receipt=R/'gates/journey-package/build-new-island-sky-seam-1/package.json'
assert sha(receipt)=='bddfd5b2f814804f6e245667a03e4ff6952bd5079eb72ce47db074889b8e02b0'
assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')=='7dd1ae6abcef653c3a1b4846b6880a99966d77bce6043e8f55ad1a863c0c42c7'
source=read(R/'gates/journey-package/runtime-aaa186-home-approach-1/review-plan.json');commands=['log LogCsvProfiler Warning','csv.Benchmark 0'];views=[]
def at(frame,cmd):commands.append('DEFER '*frame+cmd)
at(60,'ToggleDebugCamera');at(90,'r.GPUCsvStatsEnabled 1');at(110,'ke DebugCameraController ToggleDisplay')
for k,v in {'r.ProfileGPU.ShowUI':0,'r.ProfileGPU.Sort':0,'r.ProfileGPU.ThresholdPercent':0,'r.ProfileGPU.TableFormatting':0,'r.ProfileGPU.ShowLeafEvents':1}.items():at(100,k+' '+str(v))
for i,index in enumerate([719,360]):
    pose=source['poses'][index];start=120+i*600;name=f'approach_{index:03d}';csvname='aaa189-package-'+name
    at(start,pose['camera_command']);at(start+118,'csvprofile STARTFILE='+csvname);at(start+120,'csvprofile FRAMES=300')
    at(start+185,'r.ShowMaterialDrawEvents 1');at(start+200,'ProfileGPU');at(start+240,'r.ShowMaterialDrawEvents 0')
    at(start+260,'foliage.LogFoliageFrame');at(start+320,'SHOT filename='+(OUT/'Frames'/(name+'.png')).as_posix()+' -nosuffix')
    views.append(dict(name=name,pose=pose,csv=csvname+'.csv',csv_frames=300,profile_frame=start+200,foliage_frame=start+260,shot_frame=start+320))
at(1140,'r.GPUCsvStatsEnabled 0');at(1145,'QUIT')
file=OUT/'Binaries/commands.txt';file.write_text('\n'.join(commands)+'\n')
plan=dict(result='PACKAGED_DIAGNOSTIC_PREPARED',run=OUT.name,views=views,commands_sha256=sha(file),package_receipt=str(receipt),package_sha256=sha(receipt),scope='Current H182 package, mono offscreen1600x900, fixed1/30s simulation; native GPU material-event snapshots with diagnostic overhead. CSV verifies actual camera; no performance-gain, flight-input, headset or full-AAA acceptance.')
(OUT/'review-plan.json').write_text(json.dumps(plan,indent=2)+'\n');(H/'package-plan.json').write_text(json.dumps(plan,indent=2)+'\n')
print(OUT)
