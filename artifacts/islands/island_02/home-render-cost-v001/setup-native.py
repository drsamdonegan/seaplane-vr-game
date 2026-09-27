from pathlib import Path
H=Path(__file__).parent;R=H.parents[3]
for name in ('operate.py','capture.py'):
 text=(H.with_name('sky-streak-v001')/name).read_text().replace('aaa182','aaa183').replace('SKY_STREAK1_','HOME_COST1_')
 (H/name).write_text(text)
p=R/'scripts/game/new_island_rock_patch_native.py';b=p.read_bytes();old=b"    if mode.startswith('SKY_STREAK1_'):"
assert b.count(old)==1
p.write_bytes(b.replace(old,b"    if mode.startswith('HOME_COST1_'):\n        sub='home-render-cost-v001';mode=mode.removeprefix('HOME_COST1_')\n    elif mode.startswith('SKY_STREAK1_'):"))
text=(H.with_name('aerial-cost-v001')/'perf.py').read_text()
text=text.replace("['baseline','canopy','baseline','ground','baseline','sea','baseline','terrain','baseline']","['baseline','canopy','baseline','other_instances','baseline']")
text=text.replace('AERIAL_COST_TIMING_RESTORED','HOME_COST_TIMING_RESTORED')
(H/'perf.py').write_text(text)
