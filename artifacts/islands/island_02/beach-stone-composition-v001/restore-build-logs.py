"""Keep generated build evidence, restore the prior unrelated file-order logs."""
from pathlib import Path
import json,hashlib,shutil
H=Path(__file__).parent;R=H.parents[3];P=H.with_name('home-bank-plants-v001')/'protected-build-logs'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
expected=json.loads((H/'protected-current.json').read_text(encoding='utf-8'))
for key,digest in expected.items():
 p=R/key
 if sha(p)==digest:continue
 assert p.name in ['EditorOpenOrder.log','CookerOpenOrder.log'],key
 source=P/p.name;assert sha(source)==digest
 dest=H/('postbuild-'+p.name);assert not dest.exists();shutil.copyfile(p,dest);shutil.copyfile(source,p);assert sha(p)==digest
assert all(sha(R/k)==v for k,v in expected.items())
(H/'protected-restored.json').write_text(json.dumps(dict(result='PROTECTED_FILES_EXACT',files=len(expected)),indent=2))
print('27 protected files exact.')
