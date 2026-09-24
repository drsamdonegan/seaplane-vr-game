"""Prepare a strictly scoped checkpoint for the rejected pilot."""
from pathlib import Path
import subprocess,ast
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;C=R/'gates/mcp/aaa47-reef-bed-checkpoint';D=Path('D:/SeaplaneVR-Authoring/new-island/controls/aaa47-reef-bed-checkpoint')
assert not C.exists() and not D.exists();D.mkdir();subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{C}' -Target '{D}' | Out-Null"],check=True)
t=(R/'gates/mcp/aaa46-reef-bed-checkpoint/checkpoint-commit.py').read_text().replace('reef-bed-v001','reef-bed-v002').replace('2026-09-20-reef-bed','2026-09-20-reef-bed-02').replace('REEF_BED_REJECTED_PRODUCTION_EXACT','REEF_BED2_REJECTED_PRODUCTION_EXACT')
t=t.replace("paths=['.gitattributes'", "paths=['unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/ReefBed_V2Trial/M_FracturedBed02.uasset','.gitattributes'")
ast.parse(t);(C/'checkpoint-commit.py').write_text(t)
print('Prepared scoped source/evidence/unassigned-material checkpoint; no production map.')
