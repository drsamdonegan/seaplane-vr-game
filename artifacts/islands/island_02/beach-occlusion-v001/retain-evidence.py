from pathlib import Path
import json,zipfile,hashlib,shutil
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;A=R/'docs/audits/new-island/2026-09-20-beach-occlusion';B=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
review=json.loads((H/'visual-review.json').read_text());rows=[]
for path in review['actually_viewed']:
 src=B/path;name=path.replace('/','-');shutil.copy2(src,A/name);rows.append(dict(source=str(src),file=name,sha256=sha(A/name),actually_viewed=True))
runtime=R/'gates/journey-package/runtime-beach-occlusion-review-1';package_review=json.loads((H/'package-images-viewed.json').read_text())
for name in package_review['views']:
 src=runtime/(name+'.png');dest=A/('packaged-'+name+'.png');shutil.copy2(src,dest);rows.append(dict(source=str(src),file=dest.name,sha256=sha(dest),actually_viewed=True))
entries=[];archive=A/'raw-evidence.zip';assert not archive.exists()
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for folder in sorted(B.glob('aaa41-*')):
  for p in sorted(folder.rglob('*')):
   if p.is_file():
    name='native/'+p.relative_to(B).as_posix();z.write(p,name);entries.append(dict(file=name,bytes=p.stat().st_size,sha256=sha(p)))
 for folder in sorted((R/'gates/mcp').glob('aaa41-*'))+[runtime]:
  if folder.name.endswith('checkpoint'):continue
  for p in sorted(folder.rglob('*')):
   if p.is_file():
    name='controls/'+folder.name+'/'+p.relative_to(folder).as_posix();z.write(p,name);entries.append(dict(file=name,bytes=p.stat().st_size,sha256=sha(p)))
with zipfile.ZipFile(archive) as z:assert len(z.namelist())==len(entries) and z.testzip() is None
r=dict(result='BEACH_CONTACT_AO_EVIDENCE_RETAINED',archive=archive.name,bytes=archive.stat().st_size,sha256=sha(archive),entries=entries,viewed_images=rows,whole_goal_accepted=False)
(A/'evidence-manifest.json').write_text(json.dumps(r,indent=2)+'\n');print('Retained',len(entries),'raw entries and',len(rows),'viewed images')
