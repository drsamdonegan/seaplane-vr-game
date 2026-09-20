"""Prepare a commit restricted to AAA50 art, evidence and continuation state."""
from pathlib import Path
import subprocess,ast
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
C=R/'gates/mcp/aaa50-beach-edge-checkpoint';D=Path('D:/SeaplaneVR-Authoring/new-island/controls/aaa50-beach-edge-checkpoint')
assert not C.exists() and not D.exists();D.mkdir()
subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{C}' -Target '{D}' | Out-Null"],check=True)
t=(R/'gates/mcp/aaa48-sky-composition-checkpoint/checkpoint-commit.py').read_text()
t=t.replace('sky-composition','beach-edge').replace('SkyComposition_V1Trial','BeachEdge_V1Trial').replace('SKY_COMPOSITION','BEACH_EDGE')
ast.parse(t);(C/'checkpoint-commit.py').write_text(t)
print('Prepared scoped checkpoint; no files staged')
