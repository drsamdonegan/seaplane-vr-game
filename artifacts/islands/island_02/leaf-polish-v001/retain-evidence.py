"""Archive only this pass's actual native/build/runtime receipts; hash every entry."""
from pathlib import Path
import json,hashlib,zipfile,shutil
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
A=R/'docs/audits/new-island/2026-09-19-leaf-polish';B=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert json.loads((H/'package-reverified.json').read_text())['result']=='CURRENT_ARCHIVE_SOURCE_COOK_REVERIFIED'
raw=[];images=[]
viewed={'aaa14-leaf-baseline-canopy','aaa14-leaf-baseline-overhead','aaa14-leaf-coverage-canopy','aaa14-leaf-coverage-overhead','aaa14-leaf-msaa-canopy','aaa14-leaf-final-overhead','aaa14-leaf-final-beach'}
for folder in sorted(B.glob('aaa14-leaf*')):
 for p in sorted(folder.rglob('*')):
  if not p.is_file():continue
  raw.append((p,'native/'+folder.name+'/'+p.relative_to(folder).as_posix()))
  if p.suffix=='.png' and folder.name in viewed:
   target=A/(folder.name.removeprefix('aaa14-')+'-'+p.name);shutil.copy2(p,target);assert sha(p)==sha(target);images.append(dict(file=target.name,source=str(p),sha256=sha(p),actual_viewed=True))
for folder in [R/'gates/mcp'/x for x in ['aaa14-leaf-polish-native-1','aaa14-leaf-polish-reopen-1','aaa14-leaf-polish-package-1','aaa14-leaf-polish-package-2']]+[R/'gates/journey-package'/x for x in ['build-new-island-leaf-polish-1','build-new-island-leaf-polish-2','runtime-leaf-polish-review-1']]:
 for p in sorted(folder.rglob('*')):
  if p.is_file() and '__pycache__' not in p.parts:raw.append((p,'control/'+folder.name+'/'+p.relative_to(folder).as_posix()))
for p in sorted((R/'unreal/SeaplaneVR/Saved/Profiling/CSV').glob('aaa14-leaf-abab-1-*.csv')):raw.append((p,'performance/'+p.name))
runtime=R/'gates/journey-package/runtime-leaf-polish-review-1'
for name in ['canopy_detail','lagoon_overhead','beach_to_water','shore_detail']:
 p=runtime/(name+'.png');target=A/('packaged-'+p.name);shutil.copy2(p,target);images.append(dict(file=target.name,source=str(p),sha256=sha(p),actual_viewed=True))
archive=A/'native-evidence.zip';entries=[]
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
 for p,name in raw:z.write(p,name);entries.append(dict(name=name,source=str(p),sha256=sha(p),bytes=p.stat().st_size))
with zipfile.ZipFile(archive) as z:
 for row in entries:assert hashlib.sha256(z.read(row['name'])).hexdigest()==row['sha256']
(A/'evidence-manifest.json').write_text(json.dumps(dict(result='LEAF_POLISH1_EVIDENCE_VERIFIED',archive=dict(file=archive.name,sha256=sha(archive),bytes=archive.stat().st_size),entries=entries,images=images,whole_goal_accepted=False),indent=2)+'\n')
print(json.dumps(dict(entries=len(entries),images=len(images),archive_bytes=archive.stat().st_size)))
