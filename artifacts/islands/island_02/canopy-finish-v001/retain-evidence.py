"""Retain all AAA52 attempts and only claim actually inspected views."""
from pathlib import Path
import json, zipfile, hashlib, shutil
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
B=Path('D:/SeaplaneVR-Authoring/new-island/art-native');A=R/'docs/audits/new-island/2026-09-20-canopy-surface'
runtime=R/'gates/journey-package/runtime-canopy-surface-review-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert read(runtime/'visual-review.json')['result']=='PACKAGED_CANOPY_SURFACE_VISUALLY_REVIEWED'
pairs=[('before-close-1','pilot_close'),('before-mid-1','pilot_mid'),('before-canopy-1','canopy_detail'),('before-bowl-1','bowl_waterline'),('before-unlit-1','pilot_close'),('candidate-close-1','pilot_close'),('candidate-mid-1','pilot_mid'),('candidate-canopy-1','canopy_detail'),('fresh-mid-1','pilot_mid')]
viewed=[B/('aaa52-'+folder)/(name+'.png') for folder,name in pairs]
viewed += [B/('aaa52-'+run)/('native-'+n+'.png') for run in ('surface-motion-1','original-motion-1') for n in ('003','020','037')]
viewed += [Path(row['path']) for row in read(runtime/'visual-review.json')['actually_viewed']]
rows=[]
for p in viewed:
 target=A/(p.parent.name+'-'+p.name);assert not target.exists();shutil.copy2(p,target)
 rows.append(dict(source=str(p),file=target.name,sha256=sha(target),actually_viewed=True))
folders=[('native/'+p.name,p) for p in sorted(B.glob('aaa52-*'))]
folders += [('controls/'+p.name,p) for p in sorted((R/'gates/mcp').glob('aaa52-*')) if not p.name.endswith('checkpoint')]
folders += [('runtime/'+runtime.name,runtime),('package/build-new-island-canopy-surface-1',R/'gates/journey-package/build-new-island-canopy-surface-1')]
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
r=dict(result='AAA52_EVIDENCE_RETAINED',archive=archive.name,bytes=archive.stat().st_size,sha256=sha(archive),entries=entries,viewed_images=rows,whole_goal_accepted=False)
(A/'evidence-manifest.json').write_text(json.dumps(r,indent=2)+'\n')
print(len(entries),'raw entries;',len(rows),'actually viewed images; all archived SHA256 values verified')
