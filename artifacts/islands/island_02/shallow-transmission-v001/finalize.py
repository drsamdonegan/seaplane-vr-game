"""Archive the reviewed shallow-water trials, without promoting production."""
from pathlib import Path
import json,hashlib,shutil,zipfile
H=Path(__file__).parent;R=H.parents[3];A=R/'docs/audits/new-island/2026-09-21-shallow-transmission';B=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n',encoding='utf-8')
def sha(p):
 with p.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
b=read(H/'baseline.json')['prior_baseline'];pins=read(H/'protected-before.json')
for row in pins+b['external_files']:assert sha(R/row['path'])==row['sha256'],row['path']
for path,digest in b['unrelated'].items():assert sha(R/path)==digest,path
for row in b['selectors']:assert sha(Path(row['config']))==row['sha256']
assert read(H/'asset-verification-expanded-16708.json')['packages']==read(H/'asset-verification-expanded-14876.json')['packages']==read(H/'asset-hashes-expanded.json')
assert read(H/'ownership-released.json')['result']=='ALL_OWNERS_RELEASED'
write(H/'preservation.json',dict(result='SHALLOW_TRANSMISSION_PRESERVATION_PASS',pins=len(pins),external=len(b['external_files']),unrelated=len(b['unrelated']),selectors=len(b['selectors']),production_unchanged=True,whole_goal_accepted=False))
viewed=[]
for entry in read(H/'viewed-images.json'):
 path=B/entry['file'];name=path.parent.name+'-'+path.name;shutil.copy2(path,A/name);viewed.append(dict(source=str(path),file=name,sha256=sha(path),actually_viewed=True,assessment=entry['assessment']))
entries=[]
assert not (A/'raw-evidence.zip').exists()
with zipfile.ZipFile(A/'raw-evidence.zip','w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
 for base,prefix in [(B,'native'),(R/'gates/mcp','control')]:
  for directory in sorted(base.glob('aaa80-shallow-transmission-native-*' if prefix=='control' else 'aaa80-*')):
   for p in sorted(directory.rglob('*')):
    if not p.is_file() or '__pycache__' in p.parts:continue
    name=prefix+'/'+p.relative_to(base).as_posix();z.write(p,name);entries.append(dict(file=name,sha256=sha(p),bytes=p.stat().st_size))
with zipfile.ZipFile(A/'raw-evidence.zip') as z:
 for row in entries:
  with z.open(row['file']) as stream:assert hashlib.file_digest(stream,'sha256').hexdigest()==row['sha256']
write(A/'evidence-manifest.json',dict(viewed_images=viewed,raw_records=entries,archive_sha256=sha(A/'raw-evidence.zip'),whole_goal_accepted=False))
print(json.dumps(dict(preservation='PASS',images=len(viewed),raw_files=len(entries))))
