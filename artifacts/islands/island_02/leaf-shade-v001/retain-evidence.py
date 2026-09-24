"""Archive native and packaged evidence, retaining honest image inspection coverage."""
from pathlib import Path
import json,hashlib,zipfile,shutil
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;A=R/'docs/audits/new-island/2026-09-19-leaf-shade';B=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
raw=[];images=[]
viewed={'aaa19-leaf-motion-baseline-1':{'native-003.png','native-024.png','native-037.png'},'aaa19-leaf-motion-candidate-1':{'native-003.png','native-024.png','native-037.png'},'aaa19-leaf-motion-candidate-2':{'native-003.png','native-024.png','native-037.png'}}
for folder in sorted(B.glob('aaa19-leaf-*')):
 for p in sorted(folder.rglob('*')):
  if not p.is_file():continue
  raw.append((p,'native/'+folder.name+'/'+p.relative_to(folder).as_posix()))
  if p.suffix=='.png':
   actual=p.name in viewed.get(folder.name,set()) if 'motion-' in folder.name else True
   row=dict(source=str(p),sha256=sha(p),actual_viewed=actual)
   if 'motion-' not in folder.name:
    name=folder.name.removeprefix('aaa19-leaf-')+'-'+p.name;shutil.copy2(p,A/name);assert sha(A/name)==sha(p);row['file']=name
   images.append(row)
for folder in sorted((R/'gates/mcp').glob('aaa19-leaf-shade-*')):
 if 'checkpoint' in folder.name:continue
 for p in sorted(folder.rglob('*')):
  if p.is_file() and '__pycache__' not in p.parts:raw.append((p,'control/'+folder.name+'/'+p.relative_to(folder).as_posix()))
for folder in [R/'gates/journey-package/build-new-island-leaf-shade-1',R/'gates/journey-package/build-new-island-leaf-shade-2',R/'gates/journey-package/runtime-leaf-shade-review-1']:
 for p in sorted(folder.rglob('*')):
  if p.is_file() and p.suffix.lower() in {'.json','.log','.csv','.txt','.png'}:
   raw.append((p,'package/'+folder.name+'/'+p.relative_to(folder).as_posix()))
   if p.suffix=='.png':
    name='packaged-'+p.name;shutil.copy2(p,A/name);assert sha(A/name)==sha(p);images.append(dict(file=name,source=str(p),sha256=sha(p),actual_viewed=True))
archive=A/'native-package-evidence.zip';entries=[]
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=2) as z:
 for p,name in raw:z.write(p,name);entries.append(dict(name=name,source=str(p),sha256=sha(p),bytes=p.stat().st_size))
with zipfile.ZipFile(archive) as z:
 for row in entries:assert hashlib.sha256(z.read(row['name'])).hexdigest()==row['sha256']
(A/'evidence-manifest.json').write_text(json.dumps(dict(result='LEAF_SHADE1_EVIDENCE_VERIFIED',archive=dict(file=archive.name,sha256=sha(archive),bytes=archive.stat().st_size),entries=entries,images=images,whole_goal_accepted=False),indent=2));print(json.dumps(dict(entries=len(entries),images=len(images),viewed=sum(x['actual_viewed'] for x in images),archive_bytes=archive.stat().st_size)))
