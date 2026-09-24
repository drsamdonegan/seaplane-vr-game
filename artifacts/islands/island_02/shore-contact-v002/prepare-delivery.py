from pathlib import Path
import subprocess
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;P=H.with_name('tree-breeze-v001');B=Path('D:/SeaplaneVR-Authoring/new-island')
assert not (H/'saved-manifest.json').exists(),'Completed stage: preserve existing helpers and receipts'
for n in ('prepare-runtime.py','capture-runtime.ps1','summarize-runtime.py','verify-runtime-startup.py','verify-cook.py','reverify-package.py','select-build.py','restore-build-logs.py'):
 t=(P/n).read_text().replace('tree-breeze','beach-stones').replace('TREE_BREEZE1','SHORE_CONTACT2').replace('aaa39-','aaa40-').replace('new-island-sediment-mosaic-1','new-island-tree-breeze-1').replace('Tree breeze review build','Beach stone review build')
 t=t.replace('new-island-beach-stones-1','new-island-beach-stones-2').replace('aaa40-beach-stones-package-1','aaa40-beach-stones-package-2')
 (H/n).write_text(t.rstrip()+'\n')
for n in ('motion.py','capture-motion.py'):
 t=(H.with_name('weathered-stones-v001')/n).read_text().replace('WEATHERED_STONES1','SHORE_CONTACT2').replace('first=[32,209,2.6];last=[36,213,2.6]','first=[-29,229,2.7];last=[-22,233,2.7]').replace('aim=N.local_world(p,[37,219,-.7])','aim=N.local_world(p,[-25,235,2])')
 (H/n).write_text(t)
name='aaa40-beach-stones-package-2';c=R/'gates/mcp'/name;b=B/'controls'/name;assert not c.exists() and not b.exists();b.mkdir();subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{c}' -Target '{b}' | Out-Null"],check=True)
(c/'build.ps1').write_text((R/'gates/mcp/aaa39-tree-breeze-package-1/build.ps1').read_text().replace('new-island-tree-breeze-1','new-island-beach-stones-2'))
a=R/'docs/audits/new-island/2026-09-20-beach-stones';b=B/'audits/2026-09-20-beach-stones';assert not a.exists() and not b.exists();b.mkdir();subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{a}' -Target '{b}' | Out-Null"],check=True)
print('Prepared bounded motion and delivery helpers')
