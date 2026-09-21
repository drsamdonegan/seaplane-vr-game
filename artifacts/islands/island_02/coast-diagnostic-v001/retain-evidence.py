"""Archive the exact diagnostics and explicitly viewed native frames."""
from pathlib import Path
import json,hashlib,shutil,zipfile
H=Path(__file__).parent;R=H.parents[3];A=R/'docs/audits/new-island/2026-09-21-coast-diagnostic';B=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert read(H/'ownership-released.json')['result']=='ALL_OWNERS_RELEASED'
assert read(H/'preservation.json')['result']=='COAST_DIAGNOSTIC_PRESERVATION_PASS'
assert read(H/'asset-verification-2396.json')['packages']==read(H/'asset-hashes.json')
v=read(H/'visual-review.json');images=[B/run/name for run,name in v['stills'].items()]
images += [B/run/(name+'.png') for run,names in v['motion_samples'].items() for name in names]
viewed=[]
for p in images:
 dest=A/(p.parent.name+'-'+p.name);assert not dest.exists();shutil.copy2(p,dest);assert sha(p)==sha(dest);viewed.append(dict(source=str(p),file=dest.name,sha256=sha(p),actually_viewed=True))
entries=[];archive=A/'raw-evidence.zip';assert not archive.exists()
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
 for base,prefix in [(B,'native'),(R/'gates/mcp','control')]:
  for directory in sorted(base.glob('aaa76-*')):
   if not directory.is_dir():continue
   for p in sorted(directory.rglob('*')):
    if not p.is_file() or '__pycache__' in p.parts or p.suffix=='.pyc':continue
    name=prefix+'/'+p.relative_to(base).as_posix();z.write(p,name);entries.append(dict(file=name,bytes=p.stat().st_size,sha256=sha(p)))
 for p in H.glob('*.csv'):
  name='csv/'+p.name;z.write(p,name);entries.append(dict(file=name,bytes=p.stat().st_size,sha256=sha(p)))
with zipfile.ZipFile(archive) as z:
 assert len(z.namelist())==len(entries)==len(set(z.namelist()))
 for row in entries:
  with z.open(row['file']) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==row['sha256']
(A/'evidence-manifest.json').write_text(json.dumps(dict(result='AAA76_EVIDENCE_RETAINED',archive=archive.name,sha256=sha(archive),entries=entries,viewed_images=viewed,whole_goal_accepted=False),indent=2)+'\n')
print(json.dumps(dict(raw_records=len(entries),viewed=len(viewed),archive_bytes=archive.stat().st_size)))
