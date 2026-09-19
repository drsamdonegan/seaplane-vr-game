from pathlib import Path
import json,subprocess,hashlib
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=R/'artifacts/islands/island_02/sediment-mosaic-v001';P=H.with_name('weathered-stones-v001');B=Path('D:/SeaplaneVR-Authoring/new-island')
for n in ('motion.py','capture-motion.py','prepare-runtime.py','capture-runtime.ps1','summarize-runtime.py','verify-runtime-startup.py','verify-cook.py','reverify-package.py','select-build.py','restore-build-logs.py'):
 t=(P/n).read_text().replace('weathered-stones','sediment-mosaic').replace('WEATHERED_STONES1','SEDIMENT_MOSAIC1').replace('aaa36-','aaa37-').replace('new-island-sediment-mosaic-2','new-island-sediment-mosaic-1').replace('new-island-twig-continuity-1','new-island-weathered-stones-2').replace('Weathered shoreline stone','Sediment mosaic')
 if n=='verify-cook.py':
  a="include('/Game/SeaplaneVR/Islands/Island02/ShorePattern_V1Trial/M_BeachContactBlend01_Pattern03')\ninclude('/Game/SeaplaneVR/Islands/Island02/ShorePattern_V1Trial/M_ShoreFinish03_Pattern03')"
  t=t.replace(a,"for row in read(H/'prepared3.json')['proof'].values():include(row['parent'])")
 (H/n).write_text(t.rstrip()+'\n')
for name in ('aaa37-sediment-mosaic-package-1','aaa37-sediment-fresh-1'):
 c=R/'gates/mcp'/name;b=B/'controls'/name;assert not c.exists() and not b.exists();b.mkdir();subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{c}' -Target '{b}' | Out-Null"],check=True)
p=R/'gates/mcp/aaa37-sediment-mosaic-package-1/build.ps1';p.write_text((R/'gates/mcp/aaa36-weathered-stones-package-1/build-2.ps1').read_text().replace('new-island-weathered-stones-2','new-island-sediment-mosaic-1').rstrip()+'\n')
p=R/'gates/mcp/aaa37-sediment-fresh-1/launch.ps1';p.write_text((R/'gates/mcp/aaa37-sediment-native-1/launch.ps1').read_text().replace('aaa37-sediment-native-1','aaa37-sediment-fresh-1').rstrip()+'\n')
a=R/'docs/audits/new-island/2026-09-20-sediment-mosaic';b=B/'audits/2026-09-20-sediment-mosaic';assert not a.exists() and not b.exists();b.mkdir(parents=True);subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{a}' -Target '{b}' | Out-Null"],check=True)
rows=json.loads((P/'protected-before.json').read_text());prior=json.loads((P/'saved-manifest.json').read_text());rows += [dict(path='unreal/SeaplaneVR/Content/'+p,sha256=d) for p,d in prior['new_packages'].items()]
for row in rows:
 with (R/row['path']).open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==row['sha256'],row['path']
(H/'protected-before.json').write_text(json.dumps(rows,indent=2)+'\n')
print('Delivery helpers, motion and preservation baseline ready',len(rows))
