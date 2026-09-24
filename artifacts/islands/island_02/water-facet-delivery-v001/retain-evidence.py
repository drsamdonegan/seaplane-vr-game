"""Retain native authoring/build/runtime evidence and verify every archive member."""
from pathlib import Path
import json,hashlib,zipfile,shutil
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
archive=H/'native-evidence.zip';assert not archive.exists();sources=[]
for root in sorted((R/'gates/mcp').glob('aaa160-water-facet-delivery-native-*')):
 for p in root.rglob('*'):
  if p.is_file():sources.append((p,'editor/'+root.name+'/'+p.relative_to(root).as_posix()))
for root in sorted(Path('D:/SeaplaneVR-Authoring/new-island/art-native').glob('aaa160-*')):
 for p in root.rglob('*'):
  if p.is_file():sources.append((p,'native/'+root.name+'/'+p.relative_to(root).as_posix()))
for name in ['build-new-island-water-facet-1','runtime-water-facet-review-1']:
 root=R/'gates/journey-package'/name
 for p in root.rglob('*'):
  if p.is_file():sources.append((p,'package/'+name+'/'+p.relative_to(root).as_posix()))
root=R/'gates/mcp/aaa160-water-facet-package-1'
for p in root.rglob('*'):
 if p.is_file():sources.append((p,'preservation/'+p.relative_to(root).as_posix()))
names=[name for _,name in sources];assert len(names)==len(set(names));records=[]
with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for p,name in sources:
  digest=sha(p);z.write(p,name);assert sha(p)==digest;records.append(dict(path=name,source=str(p),sha256=digest,bytes=p.stat().st_size))
with zipfile.ZipFile(archive) as z:
 for row in records:
  with z.open(row['path']) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==row['sha256']
(H/'native-evidence-manifest.json').write_text(json.dumps(dict(result='EVERY_ARCHIVE_MEMBER_VERIFIED',archive_sha256=sha(archive),files=records),indent=2)+'\n')
run=R/'gates/journey-package/runtime-water-facet-review-1'
for name in ['sun_patch','float_water','arch_passage','home_water']:shutil.copy2(run/(name+'.png'),H/('packaged-'+name+'.png'))
for name in ['visual-review.json','metrics.json','startup-contract.json','combat-startup.json']:shutil.copy2(run/name,H/('runtime-'+name))
print(json.dumps(dict(result='EVERY_ARCHIVE_MEMBER_VERIFIED',files=len(records),bytes=archive.stat().st_size)))
