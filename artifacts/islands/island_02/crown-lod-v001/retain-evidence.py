"""Retain this pass's source/native/build/runtime receipts and verified visual evidence."""
from pathlib import Path
import json,hashlib,zipfile,shutil
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;A=R/'docs/audits/new-island/2026-09-19-crown-lod';B=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert json.loads((H/'package-reverified.json').read_text())['result']=='CURRENT_ARCHIVE_SOURCE_COOK_REVERIFIED'
raw=[];images=[]
for folder in sorted(B.glob('aaa15-crown*')):
 for p in sorted(folder.rglob('*')):
  if p.is_file():raw.append((p,'native/'+folder.name+'/'+p.relative_to(folder).as_posix()))
for folder in sorted((R/'gates/mcp').glob('aaa15-crown-lod-*')):
 for p in sorted(folder.rglob('*')):
  if p.is_file() and '__pycache__' not in p.parts:raw.append((p,'control/'+folder.name+'/'+p.relative_to(folder).as_posix()))
for folder in [R/'gates/journey-package'/x for x in ['build-new-island-crown-lod-1','runtime-crown-lod-review-1']]:
 for p in sorted(folder.rglob('*')):
  if p.is_file() and '__pycache__' not in p.parts:raw.append((p,'control/'+folder.name+'/'+p.relative_to(folder).as_posix()))
for p in sorted((R/'unreal/SeaplaneVR/Saved/Profiling/CSV').glob('aaa15-crown-*.csv')):raw.append((p,'performance/'+p.name))
mapping={'native-canopy-before.png':B/'aaa15-crown-baseline-canopy-1/canopy_detail.png','native-canopy-after.png':B/'aaa15-crown-candidate-canopy-1/canopy_detail.png','native-overhead-before.png':B/'aaa15-crown-baseline-overhead-1/lagoon_overhead.png','native-overhead-after.png':B/'aaa15-crown-candidate-overhead-1/lagoon_overhead.png','native-canopy-reopened.png':B/'aaa15-crown-fresh-canopy-1/canopy_detail.png'}
for name in ['canopy_detail','lagoon_overhead','whole_island']:mapping['packaged-'+name+'.png']=R/'gates/journey-package/runtime-crown-lod-review-1'/(name+'.png')
for name,p in mapping.items():
 target=A/name;shutil.copy2(p,target);assert sha(p)==sha(target);images.append(dict(file=name,source=str(p),sha256=sha(p),actual_viewed=True))
archive=A/'native-evidence.zip';entries=[]
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
 for p,name in raw:z.write(p,name);entries.append(dict(name=name,source=str(p),sha256=sha(p),bytes=p.stat().st_size))
with zipfile.ZipFile(archive) as z:
 for row in entries:assert hashlib.sha256(z.read(row['name'])).hexdigest()==row['sha256']
(A/'evidence-manifest.json').write_text(json.dumps(dict(result='CROWN_LOD1_EVIDENCE_VERIFIED',archive=dict(file=archive.name,sha256=sha(archive),bytes=archive.stat().st_size),entries=entries,images=images,whole_goal_accepted=False),indent=2));print(json.dumps(dict(entries=len(entries),images=len(images),archive_bytes=archive.stat().st_size)))
