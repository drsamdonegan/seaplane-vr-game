"""Prepare scoped retention/checkpoint scripts, never stage unrelated work."""
from pathlib import Path
import subprocess,ast
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;P=H.with_name('beach-edge-v001');B=Path('D:/SeaplaneVR-Authoring/new-island')
for logical,physical in [(R/'docs/audits/new-island/2026-09-20-shoreline-form',B/'audits/2026-09-20-shoreline-form'),(R/'gates/mcp/aaa51-shoreline-form-checkpoint',B/'controls/aaa51-shoreline-form-checkpoint')]:
 assert not logical.exists() and not physical.exists();physical.mkdir(parents=True);subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{logical}' -Target '{physical}' | Out-Null"],check=True)
t=(P/'retain-evidence.py').read_text().replace('AAA50','AAA51').replace('aaa50','aaa51').replace('beach-edge','shoreline-form').replace('PACKAGED_BEACH_EDGE','PACKAGED_SHORELINE_FORM')
a=t.index('pairs=');b=t.index('viewed=[',a)
t=t[:a]+"pairs=[('original-close-1','shore_close'),('original-profile-1','shore_profile'),('unlit-close-1','shore_close'),('original-float-1','shore_float'),('candidate-close-2','shore_close'),('candidate-profile-1','shore_profile'),('candidate-float-1','shore_float'),('candidate-beach-1','beach_to_water'),('candidate-overhead-1','lagoon_overhead'),('fresh-close-1','shore_close')]\n"+t[b:]
t=t.replace('rows=[]\nfor p in viewed:',"viewed.append(H/'proposal-profiles.png')\nrows=[]\nfor p in viewed:")
ast.parse(t);(H/'retain-evidence.py').write_text(t)
t=(R/'gates/mcp/aaa50-beach-edge-checkpoint/checkpoint-commit.py').read_text().replace('beach-edge','shoreline-form').replace('BeachEdge_V1Trial','ShorelineForm_V1Trial').replace('BEACH_EDGE','SHORELINE_FORM');ast.parse(t)
(R/'gates/mcp/aaa51-shoreline-form-checkpoint/checkpoint-commit.py').write_text(t)
p=R/'.gitattributes';t=p.read_text();assert '# AAA51 ' not in t
t+='''
# AAA51 authored shoreline form and verified delivery evidence
artifacts/islands/island_02/shoreline-form-v001/** -text whitespace=cr-at-eol
artifacts/islands/island_02/shoreline-form-v001/*.npz filter=lfs diff=lfs merge=lfs -text
artifacts/islands/island_02/shoreline-form-v001/*.blend filter=lfs diff=lfs merge=lfs -text
artifacts/islands/island_02/shoreline-form-v001/*.fbx filter=lfs diff=lfs merge=lfs -text
artifacts/islands/island_02/shoreline-form-v001/*.gz filter=lfs diff=lfs merge=lfs -text
artifacts/islands/island_02/shoreline-form-v001/*.rollback filter=lfs diff=lfs merge=lfs -text
artifacts/islands/island_02/shoreline-form-v001/*.png filter=lfs diff=lfs merge=lfs -text
docs/audits/new-island/2026-09-20-shoreline-form/** -text whitespace=cr-at-eol
docs/audits/new-island/2026-09-20-shoreline-form/*.png filter=lfs diff=lfs merge=lfs -text
docs/audits/new-island/2026-09-20-shoreline-form/*.zip filter=lfs diff=lfs merge=lfs -text
''';p.write_text(t)
print('Prepared evidence archive and scoped checkpoint helpers; nothing staged')
