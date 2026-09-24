"""Prepare isolated current-package verification and protect unrelated build logs."""
from pathlib import Path
import json,hashlib,shutil,subprocess
H=Path(__file__).parent;R=H.parents[3];P=H.with_name('camp-detail-v003')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
for name in ('build-owned.ps1','capture-runtime.ps1','prepare-runtime.py','summarize-runtime.py','check-combat-startup.py','verify-runtime-startup.py','reverify-package.py','restore-build-logs.ps1','verify-selection.py'):
 dest=H/name;assert not dest.exists()
 text=(P/name).read_text(encoding='utf-8').replace('new-island-camp-detail-1','new-island-beach-remesh-2').replace('runtime-camp-detail-review-1','runtime-beach-remesh-review-1').replace('aaa122-camp-package-1','aaa129-beach-package-1').replace('aaa122-replacement','aaa129-replacement').replace('aaa122-postcook','aaa129-postcook').replace('eleven new assets','nine new assets')
 if name=='build-owned.ps1':text=text.replace("$ErrorActionPreference='Stop'", "$ErrorActionPreference='Stop'\n$env:TEMP='D:/SeaplaneVR-Authoring/new-island/editor-temp'\n$env:TMP=$env:TEMP")
 dest.write_text(text,encoding='utf-8')
text=(P/'verify-cook.py').read_text(encoding='utf-8').replace('build-new-island-camp-detail-1','build-new-island-beach-remesh-2')
for source,dest in [('candidate-water-graph.json','water-candidate-graph.json'),('direct-texture-bindings.json','water-texture-bindings.json')]:
 shutil.copyfile(Path('D:/SeaplaneVR-Authoring/new-island/art-native/aaa129-water-1')/source,H/dest)
text=text.replace("water=read(H.with_name('horizon-water-v001')/'HorizonFiltered01.json')", "water=read(H/'water-manifest.json');water.update(packages={p:d for p,d in saved['packages'].items() if '/BeachRemeshWater_V1Trial/' in p},graph=read(H/'water-candidate-graph.json'),texture_bindings=read(H/'water-texture-bindings.json'))")
# Include actual current mesh, parent, instance and both bathymetry bindings.
text=text.replace("missing=sorted(required-set(cooked));", "remesh=read(H/'water-manifest.json');include(remesh['texture']);include(remesh['parent']);include(remesh['material'])\nfor path,digest in saved['packages'].items():\n assert sha(R/path)==digest,path\nmissing=sorted(required-set(cooked));")
(H/'verify-cook.py').write_text(text,encoding='utf-8')
gate=R/'gates/mcp/aaa129-beach-package-1';back=Path('D:/SeaplaneVR-Authoring/new-island/gates/aaa129-beach-package-1');assert not gate.exists() and not back.exists();back.mkdir(parents=True)
subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{gate}' -Target '{back}' | Out-Null"],check=True)
rows=[]
for name,digest in read(H/'baseline.json')['unrelated'].items():
 p=R/name;assert sha(p)==digest;dest=gate/'preserved'/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dest);assert sha(dest)==digest;rows.append(dict(path=name,sha256=digest))
(gate/'unrelated-before.json').write_text(json.dumps(rows,indent=2)+'\n')
print('Isolated delivery helpers prepared; all19unrelated files backed up exactly.')
