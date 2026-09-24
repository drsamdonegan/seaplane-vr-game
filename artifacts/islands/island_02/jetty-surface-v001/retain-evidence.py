"""Retain all AAA53 attempts and only claim actually inspected views."""
from pathlib import Path
import json, zipfile, hashlib, shutil
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
B=Path('D:/SeaplaneVR-Authoring/new-island/art-native');A=R/'docs/audits/new-island/2026-09-20-jetty-surface'
runtime=R/'gates/journey-package/runtime-jetty-surface-review-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert read(runtime/'visual-review.json')['result']=='PACKAGED_JETTY_SURFACE_VISUALLY_REVIEWED'
pairs=[('before-jetty-1','jetty_close'),('before-deck-1','jetty_deck'),('before-camp-1','camp_close'),('before-barrel-1','barrel_detail'),('surface01-jetty-2','jetty_close'),('surface01-deck-1','jetty_deck'),('surface02-barrel-1','barrel_detail'),('surface02-jetty-1','jetty_close'),('surface02-camp-1','camp_close'),('surface03-barrel-1','barrel_detail'),('fresh-barrel-1','barrel_detail')]
viewed=[B/('aaa53-'+folder)/(name+'.png') for folder,name in pairs]
viewed += [B/('aaa53-'+run)/('native-'+n+'.png') for run in ('surface02-motion-2','original-motion-1','surface03-motion-1') for n in ('003','022','041')]
viewed += [Path(row['path']) for row in read(runtime/'visual-review.json')['actually_viewed']]
rows=[]
for p in viewed:
 target=A/(p.parent.name+'-'+p.name);assert not target.exists();shutil.copy2(p,target)
 rows.append(dict(source=str(p),file=target.name,sha256=sha(target),actually_viewed=True))
folders=[('native/'+p.name,p) for p in sorted(B.glob('aaa53-*'))]
folders += [('controls/'+p.name,p) for p in sorted((R/'gates/mcp').glob('aaa53-*')) if not p.name.endswith('checkpoint')]
folders += [('runtime/'+runtime.name,runtime),('package/build-new-island-jetty-surface-1',R/'gates/journey-package/build-new-island-jetty-surface-1')]
entries=[];archive=A/'raw-evidence.zip';assert not archive.exists()
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for prefix,folder in folders:
  for p in sorted(folder.rglob('*')):
   if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc':
    name=prefix+'/'+p.relative_to(folder).as_posix();z.write(p,name)
    entries.append(dict(file=name,bytes=p.stat().st_size,sha256=sha(p)))
with zipfile.ZipFile(archive) as z:
 assert len(z.namelist())==len(entries)==len(set(z.namelist()))
 for row in entries:
  with z.open(row['file']) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==row['sha256'],row['file']
r=dict(result='AAA53_EVIDENCE_RETAINED',archive=archive.name,bytes=archive.stat().st_size,sha256=sha(archive),entries=entries,viewed_images=rows,whole_goal_accepted=False)
(A/'evidence-manifest.json').write_text(json.dumps(r,indent=2)+'\n')
print(len(entries),'raw entries;',len(rows),'actually viewed images; all archived SHA256 values verified')
