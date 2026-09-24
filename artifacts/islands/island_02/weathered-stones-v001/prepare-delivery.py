from pathlib import Path
import subprocess,json,hashlib
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;P=H.with_name('twig-continuity-v001');B=Path('D:/SeaplaneVR-Authoring/new-island')
for name in ('prepare-runtime.py','capture-runtime.ps1','summarize-runtime.py','verify-runtime-startup.py','verify-cook.py','reverify-package.py','select-build.py','restore-build-logs.py'):
 text=(P/name).read_text().replace('twig-continuity','weathered-stones').replace('aaa34-','aaa36-').replace('new-island-weathered-stones-1','new-island-weathered-stones-2').replace('new-island-shelf-transition-1','new-island-twig-continuity-1').replace('Source-derived twig continuity','Weathered shoreline stone')
 if name=='prepare-runtime.py':text=text.replace('commands=[]; records=[]',"views.update(stone_close=dict(position=[35,213,1.05],target=[37,217,-1]))\ncommands=[]; records=[]")
 (H/name).write_text(text)
control=R/'gates/mcp/aaa36-weathered-stones-package-1';target=B/'controls/aaa36-weathered-stones-package-1';assert not control.exists() and not target.exists();target.mkdir()
subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{control}' -Target '{target}' | Out-Null"],check=True)
(control/'build.ps1').write_text((R/'gates/mcp/aaa34-twig-continuity-package-1/build.ps1').read_text().replace('twig-continuity','weathered-stones'))
rows=json.loads((P/'protected-before.json').read_text());prior=json.loads((P/'saved-manifest.json').read_text());rows += [dict(path='unreal/SeaplaneVR/Content/'+p,sha256=d) for p,d in prior['new_packages'].items()]
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
for row in rows:assert sha(R/row['path'])==row['sha256'],row['path']
(H/'protected-before.json').write_text(json.dumps(rows,indent=2)+'\n')
print('Delivery helpers prepared; protected file hashes match')
