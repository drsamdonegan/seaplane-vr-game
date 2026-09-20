"""Prepare a commit restricted to the rejected capture study and continuation state."""
from pathlib import Path
import subprocess,ast
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;C=R/'gates/mcp/aaa49-water-sky-checkpoint';D=Path('D:/SeaplaneVR-Authoring/new-island/controls/aaa49-water-sky-checkpoint')
assert not C.exists() and not D.exists();D.mkdir();subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{C}' -Target '{D}' | Out-Null"],check=True)
t=(R/'gates/mcp/aaa48-sky-composition-checkpoint/checkpoint-commit.py').read_text().replace('sky-composition','water-sky').replace('SkyComposition_V1Trial','WaterSky_V1Trial').replace('SKY_COMPOSITION_PRESERVATION_PASS','WATER_SKY_REJECTED_PRODUCTION_EXACT').replace('SKY_COMPOSITION','WATER_SKY').replace(",'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'",'').replace("read(H/'launcher-selection.json')","read(H/'baseline.json')");ast.parse(t);(C/'checkpoint-commit.py').write_text(t)
print('Prepared scoped study checkpoint; no production map included')
