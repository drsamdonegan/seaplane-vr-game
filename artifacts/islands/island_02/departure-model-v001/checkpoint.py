from pathlib import Path
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
p=R/'docs/goals/GAME-STATE.md';before=(H/'GAME-STATE.before.md').read_bytes()
assert p.read_bytes()==before
old=b'Updated 2026-09-24. **NI-AAA priority: AAA194 measured turn/coast; plan a viable departure path.**'
new=b'Updated 2026-09-24. **NI-AAA priority: AAA195 moving model verified; plan a clear approach to a viable departure berth.**'
assert before.count(old)==1
marker=b'**AAA194 continuation'
assert before.count(marker)==1
checkpoint=(H/'CHECKPOINT.md').read_text().replace('\r\n','\n').rstrip()+'\n\n'
out=before.replace(old,new).replace(marker,checkpoint.replace('\n','\r\n').encode()+marker,1)
p.write_bytes(out)
print('Updated the single NEW-ISLAND state block; preserved existing bytes elsewhere.')
