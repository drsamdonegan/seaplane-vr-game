from pathlib import Path
import subprocess
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
name='aaa35-water-continuity-checkpoint';p=R/'gates/mcp'/name;t=Path('D:/SeaplaneVR-Authoring/new-island/controls')/name
assert not p.exists() and not t.exists();t.mkdir()
subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{p}' -Target '{t}' | Out-Null"],check=True)
text=(R/'gates/mcp/aaa34-twig-continuity-checkpoint/checkpoint-commit.py').read_text().replace('twig-continuity-v001','water-continuity-v001').replace('2026-09-20-twig-continuity','2026-09-20-water-continuity').replace('TwigContinuity_V1Trial','WaterContinuity_V1Trial').replace('TWIG_CONTINUITY','WATER_CONTINUITY')
text=text.replace(",'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'",'')
(p/'checkpoint-commit.py').write_text(text)
