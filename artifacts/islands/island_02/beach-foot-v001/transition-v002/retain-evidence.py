from pathlib import Path
import json,hashlib,zipfile,shutil
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;A=R/'docs/audits/new-island/2026-09-19-beach-foot';B=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
raw=[];images=[];review=json.loads((H/'visual-review.json').read_text());viewed=set(review['native_views_actually_inspected'])|{'aaa22-beach-foot-baseline-contact-1/contact_close.png','aaa22-beach-foot-diag-contact-1/contact_close.png','aaa22-beach-foot-candidate-contact-1/contact_close.png','aaa22-beach-foot-candidate-sand-1/beach_detail.png','aaa22-beach-foot-candidate-close-1/pebble_close.png'}
for folder in sorted(B.glob('aaa22-beach-foot*')):
 for p in sorted(folder.rglob('*')):
  if not p.is_file():continue
  raw.append((p,'native/'+folder.name+'/'+p.relative_to(folder).as_posix()))
  if p.suffix=='.png':
   actual=int(p.stem.split('-')[-1]) in review['motion_samples_actually_inspected'] if 'motion-' in folder.name else folder.name+'/'+p.name in viewed
   row=dict(source=str(p),sha256=sha(p),actual_viewed=actual)
   if 'motion-' not in folder.name:
    name=folder.name.removeprefix('aaa22-')+'-'+p.name;shutil.copy2(p,A/name);assert sha(A/name)==sha(p);row['file']=name
   images.append(row)
for folder in sorted((R/'gates/mcp').glob('aaa22-beach-foot-*')):
 if not folder.is_dir() or 'checkpoint' in folder.name:continue
 for p in sorted(folder.rglob('*')):
  if p.is_file() and '__pycache__' not in p.parts:raw.append((p,'control/'+folder.name+'/'+p.relative_to(folder).as_posix()))
for p in (R/'unreal/SeaplaneVR/Saved/Profiling/CSV').glob('aaa22-beach-foot2-perf-*.csv'):raw.append((p,'editor-csv/'+p.name))
for folder in [R/'gates/journey-package/build-new-island-beach-foot-1',R/'gates/journey-package/runtime-beach-foot-review-1']:
 for p in sorted(folder.rglob('*')):
  if p.is_file() and p.suffix.lower() in {'.json','.log','.csv','.txt','.png'}:
   raw.append((p,'package/'+folder.name+'/'+p.relative_to(folder).as_posix()))
   if p.suffix=='.png':
    assert p.name in json.loads((H/'package-images-viewed.json').read_text())['images'];name='packaged-'+p.name;shutil.copy2(p,A/name);assert sha(A/name)==sha(p);images.append(dict(file=name,source=str(p),sha256=sha(p),actual_viewed=True))
archive=A/'native-package-evidence.zip';entries=[]
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=2) as z:
 for p,name in raw:z.write(p,name);entries.append(dict(name=name,source=str(p),sha256=sha(p),bytes=p.stat().st_size))
with zipfile.ZipFile(archive) as z:
 for row in entries:
  with z.open(row['name']) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==row['sha256']
(A/'evidence-manifest.json').write_text(json.dumps(dict(result='BEACH_FOOT2_EVIDENCE_VERIFIED',archive=dict(file=archive.name,sha256=sha(archive),bytes=archive.stat().st_size),entries=entries,images=images,whole_goal_accepted=False),indent=2));print(json.dumps(dict(entries=len(entries),images=len(images),viewed=sum(x['actual_viewed'] for x in images),archive_bytes=archive.stat().st_size)))
