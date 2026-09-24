from pathlib import Path
import json,zipfile,hashlib,shutil
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;A=R/'docs/audits/new-island/2026-09-20-tree-breeze';B=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
review=json.loads((H/'visual-review.json').read_text());rows=[]
for path in review['reviewed_stills']:
 src=B/path;name=path.replace('/','-');shutil.copy2(src,A/name);rows.append(dict(source=str(src),file=name,sha256=sha(A/name),actually_viewed=True))
for run,frames in review['reviewed_motion_samples'].items():
 for i in frames:
  src=B/run/f'native-{i:03d}.png';name=run+'-'+src.name;shutil.copy2(src,A/name);rows.append(dict(source=str(src),file=name,sha256=sha(A/name),actually_viewed=True))
runtime=R/'gates/journey-package/runtime-tree-breeze-review-1'
for name in ('canopy_detail','leaf_close','bowl_waterline'):
 src=runtime/(name+'.png');dest=A/('packaged-'+name+'.png');shutil.copy2(src,dest);rows.append(dict(source=str(src),file=dest.name,sha256=sha(dest),actually_viewed=True))
entries=[];archive=A/'raw-evidence.zip';assert not archive.exists()
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for folder in sorted(B.glob('aaa39-*')):
  for p in sorted(folder.rglob('*')):
   if p.is_file():
    name='native/'+p.relative_to(B).as_posix();z.write(p,name);entries.append(dict(file=name,bytes=p.stat().st_size,sha256=sha(p)))
 for folder in sorted((R/'gates/mcp').glob('aaa39-*'))+[runtime]:
  for p in sorted(folder.rglob('*')):
   if p.is_file():
    name='controls/'+folder.name+'/'+p.relative_to(folder).as_posix();z.write(p,name);entries.append(dict(file=name,bytes=p.stat().st_size,sha256=sha(p)))
with zipfile.ZipFile(archive) as z:assert len(z.namelist())==len(entries) and z.testzip() is None
r=dict(result='TREE_BREEZE_EVIDENCE_RETAINED',archive=archive.name,bytes=archive.stat().st_size,sha256=sha(archive),entries=entries,viewed_images=rows,whole_goal_accepted=False)
(A/'evidence-manifest.json').write_text(json.dumps(r,indent=2)+'\n');print('Retained',len(entries),'raw entries and',len(rows),'viewed images')
