"""Prepare a tightly scoped commit runner; never include unrelated combat work."""
from pathlib import Path
import subprocess,ast
R=Path('C:/Users/User/Desktop/seaplane-vr-game');C=R/'gates/mcp/aaa44-lagoon-readability-checkpoint';D=Path('D:/SeaplaneVR-Authoring/new-island/controls/aaa44-lagoon-readability-checkpoint')
assert not C.exists() and not D.exists();D.mkdir();subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{C}' -Target '{D}' | Out-Null"],check=True)
t=(R/'gates/mcp/aaa43-beach-tufts-checkpoint/checkpoint-commit.py').read_text().replace("H=R/'artifacts/islands/island_02/beach-tufts-v002'","H=R/'artifacts/islands/island_02/lagoon-readability-v001'").replace("read(H/'baseline.json')['external']['preserve_external_files']","read(H/'baseline.json')['external_files']").replace('BEACH_TUFT_PRESERVATION_PASS','LAGOON_READABILITY_PRESERVATION_PASS').replace('ONLY_DECLARED_BEACH_TUFT_ART_SCOPE_STAGED','ONLY_DECLARED_LAGOON_READABILITY_SCOPE_STAGED')
a=t.index(' folders=[');b=t.index('\n for folder',a)
t=t[:a]+" folders=['artifacts/islands/island_02/lagoon-readability-v001','docs/audits/new-island/2026-09-20-lagoon-readability','unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/LagoonReadability_V1Trial']"+t[b:]
ast.parse(t);(C/'checkpoint-commit.py').write_text(t);print('Prepared scoped commit runner')
