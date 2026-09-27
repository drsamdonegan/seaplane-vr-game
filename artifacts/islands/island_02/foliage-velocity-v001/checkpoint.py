"""Atomically replace only the live AAA191 checkpoint, retaining all older history."""
from pathlib import Path
import os,shutil
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
p=R/'docs/goals/GAME-STATE.md';b=p.read_bytes();assert len(b)>1_000_000
start=b.index(b'Updated 2026-09-24. **NI-AAA priority: AAA191');end=b.index(b'**AAA190 continuation')
assert start<end
new=(H/'CHECKPOINT.md').read_text().replace('\r\n','\n').rstrip().replace('\n','\r\n').encode()+b'\r\n\r\n'
output=b[:start]+new+b[end:];tmp=p.with_suffix('.md.aaa191.tmp')
assert shutil.disk_usage(p.parent).free>len(output)*3
with tmp.open('wb') as f:f.write(output);f.flush();os.fsync(f.fileno())
assert tmp.read_bytes()==output;os.replace(tmp,p)
assert p.read_bytes()[len(b[:start])+len(new):]==b[end:]
print('AAA191 checkpoint saved atomically; all prior history exact')
