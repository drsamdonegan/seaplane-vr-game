from pathlib import Path
H=Path(__file__).parent;R=H.parents[3]
for p in [H/'verify-selection.py',H/'preservation.json']:
 t=p.read_text(encoding='utf-8');p.write_text(t.replace('all23 selected packages','all24 selected packages'),encoding='utf-8')
for p in [H/'finish-state.py',R/'docs/goals/GAME-STATE.md',R/'docs/goals/NEW-ISLAND-PROMPT.md']:
 t=p.read_text(encoding='utf-8');p.write_bytes(t.replace('runtime owners21304/motion','runtime owners21304/1792').encode())
print('Descriptive count/owner text corrected to the actual loop count and owner receipt.')
