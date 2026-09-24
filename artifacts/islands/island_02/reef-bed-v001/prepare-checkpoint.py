"""Prepare a rejection checkpoint limited to source/evidence and continuation state."""
from pathlib import Path
import subprocess,ast
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;C=R/'gates/mcp/aaa46-reef-bed-checkpoint';D=Path('D:/SeaplaneVR-Authoring/new-island/controls/aaa46-reef-bed-checkpoint')
assert not C.exists() and not D.exists();D.mkdir();subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{C}' -Target '{D}' | Out-Null"],check=True)
t=(R/'gates/mcp/aaa45-lagoon-volume-checkpoint/checkpoint-commit.py').read_text().replace('lagoon-volume','reef-bed').replace('LAGOON_VOLUME','REEF_BED').replace("'REEF_BED_PRESERVATION_PASS'","'REEF_BED_REJECTED_PRODUCTION_EXACT'")
t=t.replace(",'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'",'').replace(",'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/LagoonVolume_V1Trial'",'')
t=t.replace("read(H/'launcher-selection.json')['selectors']","read(H/'baseline.json')['selectors']")
ast.parse(t);(C/'checkpoint-commit.py').write_text(t)
print('Prepared rejection checkpoint; no map/native assets in scope')
