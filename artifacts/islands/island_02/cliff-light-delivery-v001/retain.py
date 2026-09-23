from pathlib import Path
import json,zipfile,hashlib
H=Path(__file__).parent;R=H.parents[3]
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
files=[]
for root in sorted(Path('D:/SeaplaneVR-Authoring/new-island/art-native').glob('aaa179-*')):
 if root.is_dir():
  for p in sorted(root.rglob('*')):
   if p.is_file() and '__pycache__' not in p.parts:files.append((p,'native/'+root.name+'/'+p.relative_to(root).as_posix()))
for run in ('runtime-cliff-coverage-review-1','runtime-aaa179-cliff-motion-1'):
 root=R/'gates/journey-package'/run
 for p in sorted(root.rglob('*')):
  if p.is_file() and not (root.name=='runtime-aaa179-cliff-motion-1' and p.suffix.lower()=='.png'):files.append((p,'runtime/'+root.name+'/'+p.relative_to(root).as_posix()))
root=R/'gates/journey-package/build-new-island-cliff-coverage-1'
for p in sorted(root.glob('*')):
 if p.is_file():files.append((p,'build/'+p.name))
archive=H/'native-evidence.zip';assert not archive.exists();rows=[]
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for p,name in files:z.write(p,name);rows.append(dict(source=str(p),member=name,bytes=p.stat().st_size,sha256=sha(p)))
with zipfile.ZipFile(archive) as z:
 assert sorted(z.namelist())==sorted(x['member'] for x in rows)
 for row in rows:
  with z.open(row['member']) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==row['sha256']
r=dict(result='ALL_NATIVE_EVIDENCE_ARCHIVED_REHASHED',archive=str(archive),sha256=sha(archive),files=rows,scope='All native editor evidence including comparison PNGs and failed attempts; stationary runtime includes PNGs; motion runtime excludes PNGs, whose original pixels are retained in lossless movie masters and original run paths.')
(H/'retention.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(dict(result=r['result'],files=len(rows))))
