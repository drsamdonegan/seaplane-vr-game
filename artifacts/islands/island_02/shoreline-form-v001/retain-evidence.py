"""Retain all AAA51 attempts and only claim actually inspected views."""
from pathlib import Path
import json, zipfile, hashlib, shutil
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
B=Path('D:/SeaplaneVR-Authoring/new-island/art-native');A=R/'docs/audits/new-island/2026-09-20-shoreline-form'
runtime=R/'gates/journey-package/runtime-shoreline-form-review-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert read(runtime/'visual-review.json')['result']=='PACKAGED_SHORELINE_FORM_VISUALLY_REVIEWED'
pairs=[('original-close-1','shore_close'),('original-profile-1','shore_profile'),('unlit-close-1','shore_close'),('original-float-1','shore_float'),('candidate-close-2','shore_close'),('candidate-profile-1','shore_profile'),('candidate-float-1','shore_float'),('candidate-beach-1','beach_to_water'),('candidate-overhead-1','lagoon_overhead'),('fresh-close-1','shore_close')]
viewed=[B/('aaa51-'+folder)/(name+'.png') for folder,name in pairs]
viewed += [B/'aaa51-motion-1'/('native-'+n+'.png') for n in ('003','021','040')]
viewed += [Path(row['path']) for row in read(runtime/'visual-review.json')['actually_viewed']]
viewed.append(H/'proposal-profiles.png')
rows=[]
for p in viewed:
 target=A/(p.parent.name+'-'+p.name);assert not target.exists();shutil.copy2(p,target)
 rows.append(dict(source=str(p),file=target.name,sha256=sha(target),actually_viewed=True))
folders=[('native/'+p.name,p) for p in sorted(B.glob('aaa51-*'))]
folders += [('controls/'+p.name,p) for p in sorted((R/'gates/mcp').glob('aaa51-*')) if not p.name.endswith('checkpoint')]
folders += [('runtime/'+runtime.name,runtime),('package/build-new-island-shoreline-form-1',R/'gates/journey-package/build-new-island-shoreline-form-1')]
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
r=dict(result='AAA51_EVIDENCE_RETAINED',archive=archive.name,bytes=archive.stat().st_size,sha256=sha(archive),entries=entries,viewed_images=rows,whole_goal_accepted=False)
(A/'evidence-manifest.json').write_text(json.dumps(r,indent=2)+'\n')
print(len(entries),'raw entries;',len(rows),'actually viewed images; all archived SHA256 values verified')
