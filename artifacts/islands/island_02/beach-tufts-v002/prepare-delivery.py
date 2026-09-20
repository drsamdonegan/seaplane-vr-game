"""Prepare current art+combat delivery, never select a stale package."""
from pathlib import Path
import ast,subprocess
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;P=H.with_name('beach-occlusion-v001');B=Path('D:/SeaplaneVR-Authoring/new-island')
for n in ('prepare-runtime.py','capture-runtime.ps1','summarize-runtime.py','verify-runtime-startup.py','verify-cook.py','reverify-package.py','select-build.py','restore-build-logs.ps1'):
 t=(P/n).read_text().replace('new-island-beach-occlusion-1','new-island-beach-tufts-1').replace('aaa41-beach-occlusion-package-1','aaa43-beach-tufts-package-1').replace('runtime-beach-occlusion-review-1','runtime-beach-tufts-review-1')
 if n=='select-build.py':t=t.replace("previous='D:/SeaplaneVR-Builds/new-island-beach-stones-2/archive/Windows'","previous='D:/SeaplaneVR-Builds/aerial-combat-1/archive/Windows'").replace('Beach contact shading review build','Fuller beach tufts plus existing aerial combat review build')
 if n=='verify-cook.py':
  t=t.replace("read(H/'prepared.json')","read(H.with_name('beach-occlusion-v001')/'prepared.json')").replace("read(H/'stone-prepared.json')","read(H.with_name('beach-occlusion-v001')/'stone-prepared.json')")
  t=t.replace("promotion['built_data']=","for name in ('M_RivalSurface','M_Tracer','S_Gunshot'):include('/Game/SeaplaneVR/Combat/'+name)\npromotion['built_data']=")
 if n=='prepare-runtime.py':t=t.replace("commands=[]; records=[]","views.update(grass_mid=dict(position=[-18,225,3.1],target=[-25,234,1.6]))\ncommands=[]; records=[]")
 if n.endswith('.py'):ast.parse(t)
 assert not (H/n).exists();(H/n).write_text(t)
for name,category in [('aaa43-beach-tufts-package-1','controls'),('aaa43-beach-tufts-fresh-1','controls')]:
 c=R/'gates/mcp'/name;b=B/category/name;assert not c.exists() and not b.exists();b.mkdir();subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{c}' -Target '{b}' | Out-Null"],check=True)
 if 'package' in name:(c/'build.ps1').write_text((R/'gates/mcp/aaa41-beach-occlusion-package-1/build.ps1').read_text().replace('new-island-beach-occlusion-1','new-island-beach-tufts-1'))
 else:(c/'launch.ps1').write_text((R/'gates/mcp/aaa43-beach-tufts-native-2/launch.ps1').read_text().replace('aaa43-beach-tufts-native-2',name))
a=R/'docs/audits/new-island/2026-09-20-beach-tufts';b=B/'audits/2026-09-20-beach-tufts';assert not a.exists() and not b.exists();b.mkdir();subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{a}' -Target '{b}' | Out-Null"],check=True)
print('Current art+combat package helpers prepared; no build started')
