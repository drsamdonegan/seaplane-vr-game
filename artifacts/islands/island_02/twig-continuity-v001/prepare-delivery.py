from pathlib import Path
import subprocess,json,hashlib
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;P=H.with_name('shelf-transition-v001');B=Path('D:/SeaplaneVR-Authoring/new-island')
for name in ('prepare-runtime.py','capture-runtime.ps1','summarize-runtime.py','verify-runtime-startup.py','verify-cook.py','reverify-package.py','select-build.py','restore-build-logs.py','retain-evidence.py'):
 text=(P/name).read_text().replace('shelf-transition','twig-continuity').replace('aaa33-','aaa34-').replace('SHELF_TRANSITION','TWIG_CONTINUITY').replace('new-island-shore-integration-1','new-island-shelf-transition-1')
 if name=='verify-cook.py':text=text.replace("read(H/'water-manifest.json')","read(H.with_name('shelf-transition-v001')/'water-manifest.json')")
 if name=='select-build.py':text=text.replace('Local local shelf transition review build','Source-derived twig continuity review build')
 (H/name).write_text(text)
for name in ('motion.py','capture-motion.py'):
 text=(H.with_name('foliage-normals-v001')/name).read_text().replace('FOLIAGE_NORMALS1','TWIG_CONTINUITY1');(H/name).write_text(text)
control=R/'gates/mcp/aaa34-twig-continuity-package-1';target=B/'controls/aaa34-twig-continuity-package-1';assert not control.exists() and not target.exists();target.mkdir()
subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{control}' -Target '{target}' | Out-Null"],check=True)
text=(R/'gates/mcp/aaa33-shelf-transition-package-1/build.ps1').read_text().replace('shelf-transition','twig-continuity');(control/'build.ps1').write_text(text)
text=(H/'restore-build-logs.py').read_text().replace('aaa34-twig-continuity-package-1','aaa34-twig-continuity-package-1');(H/'restore-build-logs.py').write_text(text)
rows=json.loads((R/'docs/audits/new-island/2026-09-20-shelf-transition/preservation.json').read_text())['rows'];prior=json.loads((P/'saved-manifest.json').read_text());rows += [dict(path='unreal/SeaplaneVR/Content/'+p,sha256=d) for p,d in prior['new_packages'].items()]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for row in rows:assert sha(R/row['path'])==row['sha256']
(H/'protected-before.json').write_text(json.dumps(rows,indent=2)+'\n')
import runpy
runpy.run_path(str(H/'crosscheck-verifier.py'))
print('Delivery scripts and protected hashes prepared')
