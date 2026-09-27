"""Preserve only task-produced native/build/runtime evidence, never package binaries."""
from pathlib import Path
import json,zipfile,hashlib
H=Path(__file__).parent;R=H.parents[3];target=H/'native-evidence.zip';assert not target.exists()
roots=[R/'gates/mcp/aaa181-even-home-native-1']+[R/'gates/journey-package'/name for name in ['build-home-island-refresh-1','build-home-island-refresh-2','runtime-home-refresh-review-1','runtime-home-refresh-control-1','runtime-aaa181-even-motion-1']]
files=[p for root in roots for p in root.rglob('*') if p.is_file() and p.suffix.lower() in ('.json','.log','.csv','.txt','.png')]
rows=[]
with zipfile.ZipFile(target,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=3,allowZip64=True) as z:
 for p in files:
  name=p.relative_to(R).as_posix();data=p.read_bytes();z.writestr(name,data);rows.append(dict(path=name,sha256=hashlib.sha256(data).hexdigest(),bytes=len(data)))
with zipfile.ZipFile(target) as z:
 for row in rows:assert hashlib.sha256(z.read(row['path'])).hexdigest()==row['sha256']
with target.open('rb') as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
(H/'native-evidence-manifest.json').write_text(json.dumps(dict(archive=target.name,sha256=digest,member_hashes_verified=True,files=rows),indent=2)+'\n');print('Archived and rehashed',len(rows),'native evidence files')
