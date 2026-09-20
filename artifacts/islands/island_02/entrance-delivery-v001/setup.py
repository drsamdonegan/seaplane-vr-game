from pathlib import Path
import json,hashlib,subprocess
H=Path(__file__).parent;R=H.parents[3];P=H.with_name('water-mouth-v001');D=H.with_name('water-delivery-v001')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
b=read(P/'baseline.json');b.update(parent=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),previous_turn='PROGRESS: AAA62 retained MouthBlend02 with fresh visual/persistence/timing evidence')
assert b['parent']=='cd4ee63962b14f4cd9b972eb8197be829e35d7a8'
pins=read(P/'protected-before.json')
for name,digest in read(P/'assets-verified-8136.json')['packages'].items():pins.append(dict(path='unreal/SeaplaneVR/Content/'+name,sha256=digest))
for row in pins+b['external_files']:
 p=Path(row['path']);p=p if p.is_absolute() else R/p;assert sha(p)==row['sha256'],p
for name,obj in [('baseline.json',b),('protected-before.json',pins),('candidate.json',read(P/'water-manifest.json')['candidates']['MouthBlend02']),('source-manifest.json',read(P/'source-manifest.json'))]:
 assert not (H/name).exists();(H/name).write_text(json.dumps(obj,indent=2))
(H/'world-baseline.json.gz').write_bytes((P/'world-baseline.json.gz').read_bytes())
for name in ['build-owned.ps1','capture-runtime.ps1','prepare-runtime.py','summarize-runtime.py','verify-runtime-startup.py','check-combat-startup.py','verify-cook.py','reverify-package.py','restore-build-logs.ps1','select-build.py']:
 s=(D/name).read_text(encoding='utf-8-sig').replace('new-island-water-exterior-1','new-island-water-mouth-1').replace('aaa58-water-delivery-package-1','aaa63-entrance-delivery-package-1').replace('runtime-water-exterior-review-1','runtime-water-mouth-review-1').replace('PACKAGED_WATER_EXTERIOR_VISUALLY_REVIEWED','PACKAGED_WATER_MOUTH_VISUALLY_REVIEWED')
 if name=='verify-cook.py':
  s=s.replace("len(world['actors'])==593","len(world['actors'])==594")
  s=s.replace("promotion['built_data']=", "include('/Game/SeaplaneVR/Islands/Island02/BedApron_V1Trial/SM_Island02_EntranceApron01');include('/Game/SeaplaneVR/Islands/Island02/BedApron_V1Trial/T_EntranceApron01_Bathymetry')\npromotion['built_data']=")
 if name=='select-build.py':s=s.replace('new-island-camp-cloth-2','new-island-water-exterior-1')
 (H/name).write_text(s)
for suffix in ['native-1','package-1']:
 gate=R/('gates/mcp/aaa63-entrance-delivery-'+suffix);storage=Path('D:/SeaplaneVR-Authoring/new-island/gates')/gate.name;assert not gate.exists();storage.mkdir()
 subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{gate}' -Target '{storage}' | Out-Null"],check=True)
 if suffix=='native-1':s=(R/'gates/mcp/aaa62-water-mouth-native-2/launch.ps1').read_text(encoding='utf-8-sig').replace('aaa62-water-mouth-native-2',gate.name).replace('scratch/aaa62','scratch/aaa63')
 else:s=(R/'gates/mcp/aaa58-water-delivery-package-1/build.ps1').read_text(encoding='utf-8-sig').replace('new-island-water-exterior-1','new-island-water-mouth-1').replace('water-delivery-v001','entrance-delivery-v001')
 (gate/('launch.ps1' if suffix=='native-1' else 'build.ps1')).write_text(s)
print(dict(protected=len(pins),parent=b['parent']))
