from pathlib import Path
import json,subprocess,hashlib
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;P=H.with_name('sediment-mosaic-v001');B=Path('D:/SeaplaneVR-Authoring/new-island')
for n in ('prepare-runtime.py','capture-runtime.ps1','summarize-runtime.py','verify-runtime-startup.py','verify-cook.py','reverify-package.py','select-build.py','restore-build-logs.py'):
 t=(P/n).read_text().replace('sediment-mosaic','tree-breeze').replace('SEDIMENT_MOSAIC1','TREE_BREEZE1').replace('aaa37-','aaa39-').replace('new-island-weathered-stones-2','new-island-sediment-mosaic-1')
 if n=='verify-cook.py':t=t.replace("read(H/'prepared3.json')", "read(H.with_name('sediment-mosaic-v001')/'prepared3.json')")
 (H/n).write_text(t.rstrip()+'\n')
for name in ('aaa39-tree-breeze-package-1','aaa39-tree-breeze-fresh-1'):
 c=R/'gates/mcp'/name;b=B/'controls'/name;assert not c.exists() and not b.exists();b.mkdir();subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{c}' -Target '{b}' | Out-Null"],check=True)
p=R/'gates/mcp/aaa39-tree-breeze-package-1/build.ps1';p.write_text((R/'gates/mcp/aaa37-sediment-mosaic-package-1/build.ps1').read_text().replace('new-island-sediment-mosaic-1','new-island-tree-breeze-1').rstrip()+'\n')
p=R/'gates/mcp/aaa39-tree-breeze-fresh-1/launch.ps1';p.write_text((R/'gates/mcp/aaa39-tree-breeze-native-1/launch.ps1').read_text().replace('aaa39-tree-breeze-native-1','aaa39-tree-breeze-fresh-1').rstrip()+'\n')
a=R/'docs/audits/new-island/2026-09-20-tree-breeze';b=B/'audits/2026-09-20-tree-breeze';assert not a.exists() and not b.exists();b.mkdir(parents=True);subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{a}' -Target '{b}' | Out-Null"],check=True)
rows=json.loads((P/'protected-before.json').read_text());prior=json.loads((P/'saved-manifest.json').read_text());rows += [dict(path='unreal/SeaplaneVR/Content/'+p,sha256=d) for p,d in prior['new_packages'].items()]
for row in rows:
 with (R/row['path']).open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==row['sha256'],row['path']
(H/'protected-before.json').write_text(json.dumps(rows,indent=2)+'\n')
print('Delivery helpers ready; protected files',len(rows))
