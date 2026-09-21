"""Preserve exact production and retain the bounded AAA77 evidence."""
from pathlib import Path
import json,hashlib,shutil,zipfile
H=Path(__file__).parent;R=H.parents[3];A=R/'docs/audits/new-island/2026-09-21-coast-substrate';B=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n')
def sha(p):
 with p.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
b=read(H/'baseline.json')['prior_baseline'];pins=read(H/'protected-before.json')
for row in pins+b['external_files']:assert sha(R/row['path'])==row['sha256'],row['path']
for path,digest in b['unrelated'].items():assert sha(R/path)==digest,path
for row in b['selectors']:assert sha(Path(row['config']))==row['sha256']
assert read(H/'asset-verification-1856.json')['packages']==read(H/'asset-verification-23520.json')['packages']==read(H/'asset-hashes.json')
assert read(H/'ownership-released.json')['result']=='ALL_OWNERS_RELEASED'
write(H/'preservation.json',dict(result='COAST_SUBSTRATE_PRESERVATION_PASS',pins=len(pins),external=len(b['external_files']),unrelated=len(b['unrelated']),selectors=len(b['selectors']),production_unchanged=True,whole_goal_accepted=False))
viewed=[]
for directory in sorted(B.glob('aaa77-*')):
 for path in directory.glob('*.png'):
  name=directory.name+'-'+path.name;shutil.copy2(path,A/name);viewed.append(dict(source=str(path),file=name,sha256=sha(path),actually_viewed=True))
assert len(viewed)==10
shutil.copy2(H/'arch-sections.png',A/'arch-sections.png');viewed.append(dict(source=str(H/'arch-sections.png'),file='arch-sections.png',sha256=sha(H/'arch-sections.png'),actually_viewed=True,kind='Read-only source cross-sections; not a game image'))
entries=[]
with zipfile.ZipFile(A/'raw-evidence.zip','w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
 for base,prefix in [(B,'native'),(R/'gates/mcp','control')]:
  for directory in sorted(base.glob('aaa77-coast-substrate-native-*' if prefix=='control' else 'aaa77-*')):
   for p in sorted(directory.rglob('*')):
    if not p.is_file() or '__pycache__' in p.parts:continue
    name=prefix+'/'+p.relative_to(base).as_posix();z.write(p,name);entries.append(dict(file=name,sha256=sha(p),bytes=p.stat().st_size))
with zipfile.ZipFile(A/'raw-evidence.zip') as z:
 for row in entries:assert hashlib.sha256(z.read(row['file'])).hexdigest()==row['sha256']
write(A/'evidence-manifest.json',dict(viewed_images=viewed,raw_records=entries,archive_sha256=sha(A/'raw-evidence.zip'),whole_goal_accepted=False))
print(json.dumps(dict(preservation='PASS',images=len(viewed),raw_files=len(entries))))
