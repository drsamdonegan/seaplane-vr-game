"""Atomic single-block checkpoint; retain every prior AAA191-and-earlier byte."""
from pathlib import Path
import hashlib
import json
import os
import shutil
R=Path('C:/Users/User/Desktop/seaplane-vr-game')
H=R/'artifacts/islands/island_02/route-readiness-v001'
p=R/'docs/goals/GAME-STATE.md'
before=p.read_bytes()
expected=json.loads((H/'before.json').read_text())['files']['docs/goals/GAME-STATE.md']
assert hashlib.sha256(before).hexdigest()==expected
start=before.index(b'Updated 2026-09-24. **NI-AAA priority: AAA191')
end=before.index(b'**AAA191 continuation')
new=(H/'CHECKPOINT.md').read_text().replace('\r\n','\n').rstrip().replace('\n','\r\n').encode()+b'\r\n\r\n'
output=before[:start]+new+before[end:]
assert len(before)>1_000_000 and shutil.disk_usage(p.parent).free>len(output)*3
tmp=p.with_suffix('.md.aaa192.tmp')
with tmp.open('wb') as f:f.write(output);f.flush();os.fsync(f.fileno())
assert tmp.read_bytes()==output
os.replace(tmp,p)
assert p.read_bytes()[len(before[:start])+len(new):]==before[end:]
print('AAA192 checkpoint saved; all AAA191 and earlier history exact')
