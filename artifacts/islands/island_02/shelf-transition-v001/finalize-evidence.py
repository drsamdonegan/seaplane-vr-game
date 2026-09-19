"""Retain launcher dry-run receipts produced after the archive verification."""
from pathlib import Path
import json,hashlib,zipfile
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;A=R/'docs/audits/new-island/2026-09-20-shelf-transition';C=R/'gates/mcp/aaa33-shelf-transition-package-1'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
manifest=A/'evidence-manifest.json';proof=json.loads(manifest.read_text());archive=A/proof['archive']['file'];assert sha(archive)==proof['archive']['sha256'];target='D:\\SeaplaneVR-Builds\\new-island-shelf-transition-1\\archive\\Windows';extra=[]
for name in ('main-launcher-dry-run.txt','playtest-launcher-dry-run.txt'):
 p=C/name;row=json.loads(p.read_text(encoding='utf-8-sig'));assert row['packaged_build']==target and not row['busy_processes'] and not row['performance_acceptance_eligible'];extra.append((p,'control/'+C.name+'/'+name))
with zipfile.ZipFile(archive,'a',zipfile.ZIP_DEFLATED,compresslevel=2) as z:
 for p,name in extra:
  assert name not in z.namelist();z.write(p,name);proof['entries'].append(dict(name=name,source=str(p),sha256=sha(p),bytes=p.stat().st_size))
with zipfile.ZipFile(archive) as z:
 assert len(z.namelist())==len(proof['entries'])
 for row in proof['entries']:
  with z.open(row['name']) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==row['sha256']
proof['archive'].update(sha256=sha(archive),bytes=archive.stat().st_size);manifest.write_text(json.dumps(proof,indent=2)+'\n');print(json.dumps(dict(result='FINAL_EVIDENCE_AND_TWO_LAUNCHERS_VERIFIED',entries=len(proof['entries']),archive_bytes=archive.stat().st_size)))
