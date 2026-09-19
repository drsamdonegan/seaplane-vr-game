from pathlib import Path
import subprocess
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
name='aaa34-twig-continuity-checkpoint';p=R/'gates/mcp'/name;t=Path('D:/SeaplaneVR-Authoring/new-island/controls')/name
assert not p.exists() and not t.exists();t.mkdir()
subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{p}' -Target '{t}' | Out-Null"],check=True)
text=(R/'gates/mcp/aaa33-shelf-transition-checkpoint/checkpoint-commit.py').read_text().replace('shelf-transition-v001','twig-continuity-v001').replace('2026-09-20-shelf-transition','2026-09-20-twig-continuity').replace('ShelfTransition_V1Trial','TwigContinuity_V1Trial').replace('SHELF_TRANSITION','TWIG_CONTINUITY')
(p/'checkpoint-commit.py').write_text(text)
