from pathlib import Path
import json,hashlib,zipfile,shutil
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;A=R/'docs/audits/new-island/2026-09-19-beach-grass';B=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
viewed=set(json.loads((H/'visual-review.json').read_text())['inspected'])|{'aaa23-grass-reflected-beach/beach_to_water.png'};raw=[];images=[]
for folder in sorted(B.glob('aaa23-grass-*')):
 for p in sorted(folder.rglob('*')):
  if not p.is_file():continue
  raw.append((p,'native/'+folder.name+'/'+p.relative_to(folder).as_posix()))
  if p.suffix=='.png':
   row=dict(source=str(p),sha256=sha(p),actual_viewed=folder.name+'/'+p.name in viewed)
   if 'motion-' not in folder.name:
    name=folder.name.removeprefix('aaa23-grass-')+'-'+p.name;shutil.copy2(p,A/name);assert sha(A/name)==sha(p);row['file']=name
   images.append(row)
for folder in sorted((R/'gates/mcp').glob('aaa23-beach-grass-*')):
 if not folder.is_dir() or 'checkpoint' in folder.name:continue
 for p in sorted(folder.rglob('*')):
  if p.is_file() and '__pycache__' not in p.parts:raw.append((p,'control/'+folder.name+'/'+p.relative_to(folder).as_posix()))
for p in (R/'unreal/SeaplaneVR/Saved/Profiling/CSV').glob('aaa23-grass-perf-*.csv'):raw.append((p,'editor-csv/'+p.name))
for folder in [R/'gates/journey-package/build-new-island-beach-grass-1',R/'gates/journey-package/runtime-beach-grass-review-1']:
 for p in sorted(folder.rglob('*')):
  if p.is_file() and p.suffix.lower() in {'.json','.log','.csv','.txt','.png'}:
   raw.append((p,'package/'+folder.name+'/'+p.relative_to(folder).as_posix()))
   if p.suffix=='.png':
    actually=p.name in json.loads((H/'package-images-viewed.json').read_text())['images'];name='packaged-'+p.name;shutil.copy2(p,A/name);assert sha(A/name)==sha(p);images.append(dict(file=name,source=str(p),sha256=sha(p),actual_viewed=actually))
archive=A/'native-package-evidence.zip';assert not archive.exists();entries=[]
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=2) as z:
 for p,name in raw:z.write(p,name);entries.append(dict(name=name,source=str(p),sha256=sha(p),bytes=p.stat().st_size))
with zipfile.ZipFile(archive) as z:
 for row in entries:
  with z.open(row['name']) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==row['sha256']
proof=dict(result='BEACH_GRASS_EVIDENCE_VERIFIED',archive=dict(file=archive.name,sha256=sha(archive),bytes=archive.stat().st_size),entries=entries,images=images,whole_goal_accepted=False)
(A/'evidence-manifest.json').write_text(json.dumps(proof,indent=2)+'\n');print(json.dumps(dict(entries=len(entries),images=len(images),viewed=sum(x['actual_viewed'] for x in images),archive_bytes=archive.stat().st_size)))
