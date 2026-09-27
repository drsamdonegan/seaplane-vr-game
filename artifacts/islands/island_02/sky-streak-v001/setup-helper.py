from pathlib import Path
H=Path(__file__).parent
R=Path('C:/Users/User/Desktop/seaplane-vr-game')
for name in ('operate.py','capture.py'):
    text=(H.with_name('cliff-light-even-v001')/name).read_text()
    (H/name).write_text(text.replace('aaa181','aaa182').replace('LIGHT_EVEN1_','SKY_STREAK1_'))
p=R/'scripts/game/new_island_rock_patch_native.py'
b=p.read_bytes()
old=b"    if mode.startswith('LIGHT_EVEN1_'):"
assert b.count(old)==1
new=b"    if mode.startswith('SKY_STREAK1_'):\n        sub='sky-streak-v001';mode=mode.removeprefix('SKY_STREAK1_')\n    elif mode.startswith('LIGHT_EVEN1_'):"
p.write_bytes(b.replace(old,new))
