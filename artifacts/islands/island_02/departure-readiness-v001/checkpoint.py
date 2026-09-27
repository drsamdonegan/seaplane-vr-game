"""Update the single goal block, preserving earlier state bytes verbatim."""
from pathlib import Path
R=Path('C:/Users/User/Desktop/seaplane-vr-game')
H=R/'artifacts/islands/island_02/departure-readiness-v001'
p=R/'docs/goals/GAME-STATE.md'
before=(H/'GAME-STATE.before.md').read_bytes()
assert p.read_bytes()==before
old='Updated 2026-09-24. **NI-AAA priority: AAA193 close berth verified; usable departure and return next.**'
new='Updated 2026-09-24. **NI-AAA priority: AAA194 measured turn/coast; plan a viable departure path.**\n\n'+(H/'CHECKPOINT.md').read_text().rstrip()
text=before.decode('utf-8');assert text.count(old)==1
updated=text.replace(old,new,1)
assert updated.count('<!-- NEW-ISLAND-STATE:')==1
p.write_bytes(updated.encode('utf-8'))
assert p.read_bytes().decode('utf-8').replace(new,old,1)==text
print('Single goal block updated; earlier state retained exactly')
