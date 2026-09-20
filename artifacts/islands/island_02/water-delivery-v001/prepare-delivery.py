"""Prepare scoped packaging/review utilities; does not build or select a package."""
from pathlib import Path
import subprocess
H=Path(__file__).parent;R=H.parents[3];C=H.with_name('camp-finish-v001')
for name in ('build-owned.ps1','capture-runtime.ps1','prepare-runtime.py','summarize-runtime.py','verify-runtime-startup.py','check-combat-startup.py','verify-cook.py','reverify-package.py','restore-build-logs.ps1','select-build.py','verify-preservation.py'):
 s=(C/name).read_text(encoding='utf-8-sig').replace('new-island-camp-cloth-2','new-island-water-exterior-1').replace('aaa55-camp-finish-package-1','aaa58-water-delivery-package-1').replace('runtime-camp-cloth-review-1','runtime-water-exterior-review-1').replace('PACKAGED_CAMP_CLOTH_VISUALLY_REVIEWED','PACKAGED_WATER_EXTERIOR_VISUALLY_REVIEWED').replace('CAMP_FINISH_PRESERVATION_PASS','WATER_DELIVERY_PRESERVATION_PASS')
 if name=='prepare-runtime.py':s=s.replace('commands=[]; records=[]',"views.update(arch=dict(position=[0,-28,2.6],target=[0,115,7]),exit=dict(position=[0,104,2.6],target=[0,-180,10]),inner=dict(position=[0,108,2.6],target=[0,237,3.2]))\ncommands=[]; records=[]")
 if name=='verify-cook.py':s=s.replace("include(water['parent'])","include(promotion['parent'])").replace("include(water['material'])","include(promotion['material'])").replace("promotion['built_data']=", "include(promotion['parent']);include('/Game/SeaplaneVR/Islands/Island02/WaterBand_V1Trial/T_Entrance01')\npromotion['built_data']=")
 if name=='verify-preservation.py':s=s.replace("assert read(H/'scope-proof.json')['result']=='CAMP_FINISH_SCOPE_PASS'", "assert read(H/'saved-manifest.json')['result']=='WATER_DELIVERY_FRESH_EDITOR_VERIFIED'")
 if name=='select-build.py':s=s.replace('new-island-rickety-jetty-2','new-island-camp-cloth-2').replace('Camp cloth with retained','Entrance water reflections with retained')
 (H/name).write_text(s)
gate=R/'gates/mcp/aaa58-water-delivery-package-1';storage=Path('D:/SeaplaneVR-Authoring/new-island/gates/aaa58-water-delivery-package-1');assert not gate.exists() and not storage.exists();storage.mkdir(parents=True)
subprocess.run(['pwsh','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{gate}' -Target '{storage}' | Out-Null"],check=True)
s=(R/'gates/mcp/aaa55-camp-finish-package-1/build.ps1').read_text(encoding='utf-8-sig').replace('new-island-camp-cloth-2','new-island-water-exterior-1').replace('camp-finish-v001','water-delivery-v001')
(gate/'build.ps1').write_text(s)
print('Delivery scripts prepared; not executed')
