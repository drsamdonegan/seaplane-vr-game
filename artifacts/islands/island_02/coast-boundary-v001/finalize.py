"""Preserve exact production and retain the bounded AAA79 evidence."""
from pathlib import Path
import json,hashlib,shutil,zipfile
H=Path(__file__).parent;R=H.parents[3];A=R/'docs/audits/new-island/2026-09-21-coast-boundary';B=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n')
def sha(p):
 with p.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
b=read(H/'baseline.json')['prior_baseline'];pins=read(H/'protected-before.json')
for row in pins+b['external_files']:assert sha(R/row['path'])==row['sha256'],row['path']
for path,digest in b['unrelated'].items():assert sha(R/path)==digest,path
for row in b['selectors']:assert sha(Path(row['config']))==row['sha256']
assert read(H/'asset-verification-final-24136.json')['packages']==read(H/'asset-verification-final-7764.json')['packages']==read(H/'asset-hashes-final.json')
assert read(H/'ownership-released.json')['result']=='ALL_OWNERS_RELEASED'
write(H/'preservation.json',dict(result='COAST_BOUNDARY_PRESERVATION_PASS',pins=len(pins),external=len(b['external_files']),unrelated=len(b['unrelated']),selectors=len(b['selectors']),production_unchanged=True,whole_goal_accepted=False))
viewed=[]
for directory in sorted(B.glob('aaa79-*')):
 for path in directory.glob('*.png'):
  if '-motion' in directory.name and path.name not in ('native-008.png','native-025.png','native-045.png'):continue
  name=directory.name+'-'+path.name;shutil.copy2(path,A/name);viewed.append(dict(source=str(path),file=name,sha256=sha(path),actually_viewed=True))
assert len(viewed)==26
shutil.copy2(H/'original-viewport.png',A/'original-viewport.png');viewed.append(dict(source=str(H/'original-viewport.png'),file='original-viewport.png',sha256=sha(H/'original-viewport.png'),actually_viewed=True))
entries=[]
with zipfile.ZipFile(A/'raw-evidence.zip','w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
 for base,prefix in [(B,'native'),(R/'gates/mcp','control')]:
  for directory in sorted(base.glob('aaa79-coast-boundary-native-*' if prefix=='control' else 'aaa79-*')):
   for p in sorted(directory.rglob('*')):
    if not p.is_file() or '__pycache__' in p.parts:continue
    name=prefix+'/'+p.relative_to(base).as_posix();z.write(p,name);entries.append(dict(file=name,sha256=sha(p),bytes=p.stat().st_size))
with zipfile.ZipFile(A/'raw-evidence.zip') as z:
 for row in entries:
  with z.open(row['file']) as stream:assert hashlib.file_digest(stream,'sha256').hexdigest()==row['sha256']
write(A/'evidence-manifest.json',dict(viewed_images=viewed,raw_records=entries,archive_sha256=sha(A/'raw-evidence.zip'),whole_goal_accepted=False))
print(json.dumps(dict(preservation='PASS',images=len(viewed),raw_files=len(entries))))
