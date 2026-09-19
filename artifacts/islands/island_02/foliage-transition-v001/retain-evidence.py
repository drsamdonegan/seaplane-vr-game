from pathlib import Path
import json,hashlib,zipfile,shutil
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;A=R/'docs/audits/new-island/2026-09-20-foliage-transition';B=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert json.loads((H/'owners-closed.json').read_text(encoding='utf-8-sig'))['owners']==[]
raw=[];images=[]
for folder in sorted(B.glob('aaa38-*')):
 for p in sorted(folder.rglob('*')):
  if not p.is_file():continue
  raw.append((p,'native/'+folder.name+'/'+p.relative_to(folder).as_posix()))
  viewed=p.suffix=='.png' and (folder.name!='aaa38-auto-motion-1' or p.name in ('native-003.png','native-020.png','native-039.png'))
  if viewed:
   name=folder.name+'-'+p.name;shutil.copy2(p,A/name);assert sha(A/name)==sha(p);images.append(dict(source=str(p),file=name,sha256=sha(p),actually_viewed=True))
assert len(images)==24,len(images)
for folder in sorted((R/'gates/mcp').glob('aaa38-foliage-*-*')):
 if not folder.is_dir():continue
 for p in sorted(folder.rglob('*')):
  if p.is_file() and '__pycache__' not in p.parts:raw.append((p,'control/'+folder.name+'/'+p.relative_to(folder).as_posix()))
archive=A/'native-source-restoration-evidence.zip';assert not archive.exists();entries=[]
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=2) as z:
 for p,name in raw:z.write(p,name);entries.append(dict(name=name,source=str(p),sha256=sha(p),bytes=p.stat().st_size))
with zipfile.ZipFile(archive) as z:
 for row in entries:
  with z.open(row['name']) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==row['sha256']
proof=dict(result='FOLIAGE_PILOT_EVIDENCE_VERIFIED',archive=dict(file=archive.name,sha256=sha(archive),bytes=archive.stat().st_size),entries=entries,images=images,production_change_retained=False,whole_goal_accepted=False)
(A/'evidence-manifest.json').write_text(json.dumps(proof,indent=2)+'\n');print(json.dumps(dict(entries=len(entries),images=len(images),archive_bytes=archive.stat().st_size)))
