from pathlib import Path
import subprocess
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
# Preserve each original line ending, including the parent's mixed line endings.
p=R/'scripts/game/new_island_rock_patch_native.py';base=subprocess.check_output(['git','show','HEAD:scripts/game/new_island_rock_patch_native.py'],cwd=R);data=p.read_bytes();assert b'FOLIAGE_TRANSITION1_' not in base
old=b"    if mode.startswith('SEDIMENT_MOSAIC1_'):";new=b"    if mode.startswith('FOLIAGE_TRANSITION1_'):\r\n        sub='foliage-transition-v001';mode=mode.removeprefix('FOLIAGE_TRANSITION1_')\r\n    elif mode.startswith('SEDIMENT_MOSAIC1_'):";assert base.count(old)==1;expected=base.replace(old,new);assert expected.replace(b'\r\n',b'\n')==data.replace(b'\r\n',b'\n');p.write_bytes(expected)
name='aaa38-foliage-transition-checkpoint';c=R/'gates/mcp'/name;target=Path('D:/SeaplaneVR-Authoring/new-island/controls')/name;assert not c.exists() and not target.exists();target.mkdir();subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{c}' -Target '{target}' | Out-Null"],check=True)
s=(R/'gates/mcp/aaa37-sediment-mosaic-checkpoint/checkpoint-commit.py').read_text().replace('sediment-mosaic-v001','foliage-transition-v001').replace('2026-09-20-sediment-mosaic','2026-09-20-foliage-transition').replace('SEDIMENT_MOSAIC','FOLIAGE_TRANSITION')
s=s.replace("'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap',",'')
s=s.replace("'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/SedimentMosaic_V1Trial'",','.join(repr('unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/'+x) for x in ('FoliageTransition_V1Trial','FoliageTransition_V2Trial','FoliageTransition_V3Trial','FoliageDirect_V1Trial')))
(c/'checkpoint-commit.py').write_text(s)
print('Prepared exact stage paths and restored dispatcher line endings.')
