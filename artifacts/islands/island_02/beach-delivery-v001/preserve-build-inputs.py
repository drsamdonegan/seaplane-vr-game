from pathlib import Path
import json,shutil,hashlib
H=Path(__file__).parent;R=H.parents[3];b=json.loads((H/'baseline.json').read_text());rows=[]
for p,d in b['unrelated'].items():
 with (R/p).open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==d
 target=H/'preserved'/p;target.parent.mkdir(parents=True,exist_ok=True);assert not target.exists();shutil.copy2(R/p,target);rows.append(dict(path=p,sha256=d))
(H/'unrelated-before.json').write_text(json.dumps(rows,indent=2)+'\n')
p=H.with_name('volume-delivery-v001')/'restore-build-logs.ps1';s=p.read_text().replace("'gates/mcp/aaa173-volume-package-1'", "'artifacts/islands/island_02/beach-delivery-v001'").replace('aaa173','aaa176');(H/'restore-build-logs.ps1').write_text(s)
print('19 unrelated files backed up for build preservation')
