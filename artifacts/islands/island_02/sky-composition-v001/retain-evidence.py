"""Preserve raw attempts and every actually inspected image without claiming unseen frames."""
from pathlib import Path
import json,zipfile,hashlib,shutil
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;B=Path('D:/SeaplaneVR-Authoring/new-island/art-native');A=R/'docs/audits/new-island/2026-09-20-sky-composition'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
runtime=R/'gates/journey-package/runtime-sky-composition-review-1';assert read(runtime/'visual-review.json')['result']=='PACKAGED_SKY_COMPOSITION_VISUALLY_REVIEWED'
pairs=[('original-beach-1','beach_to_water'),('original-bowl-1','bowl_waterline'),('original-home-sky-1','home_sky'),('candidate-beach-1','beach_to_water'),('candidate-bowl-1','bowl_waterline'),('candidate-home-sky-1','home_sky'),('candidate-whole-1','whole_island'),('sky-fresh-bowl-1','bowl_waterline')]
viewed=[B/('aaa48-'+folder)/(name+'.png') for folder,name in pairs]
viewed += [B/'aaa48-sky-motion-1'/('native-'+n+'.png') for n in ('000','028','056','083')]
viewed += [Path(row['path']) for row in read(runtime/'visual-review.json')['actually_viewed']]
rows=[]
for p in viewed:
 target=A/(p.parent.name+'-'+p.name);assert not target.exists();shutil.copy2(p,target);rows.append(dict(source=str(p),file=target.name,sha256=sha(target),actually_viewed=True))
folders=[('native/'+p.name,p) for p in sorted(B.glob('aaa48-*'))]+[('controls/'+p.name,p) for p in sorted((R/'gates/mcp').glob('aaa48-*')) if not p.name.endswith('checkpoint')]+[('runtime/'+p.name,p) for p in (runtime,)]+[('package/build-new-island-sky-composition-1',R/'gates/journey-package/build-new-island-sky-composition-1')]
entries=[];archive=A/'raw-evidence.zip';assert not archive.exists()
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for prefix,folder in folders:
  for p in sorted(folder.rglob('*')):
   if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc':
    name=prefix+'/'+p.relative_to(folder).as_posix();z.write(p,name);entries.append(dict(file=name,bytes=p.stat().st_size,sha256=sha(p)))
with zipfile.ZipFile(archive) as z:assert len(z.namelist())==len(entries)==len(set(z.namelist())) and z.testzip() is None
r=dict(result='AAA48_EVIDENCE_RETAINED',archive=archive.name,bytes=archive.stat().st_size,sha256=sha(archive),entries=entries,viewed_images=rows,whole_goal_accepted=False);(A/'evidence-manifest.json').write_text(json.dumps(r,indent=2)+'\n');print(len(entries),'raw entries;',len(rows),'actually viewed images')
