"""Preserve raw attempts and every actually inspected image without claiming unseen frames."""
from pathlib import Path
import json,zipfile,hashlib,shutil
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;B=Path('D:/SeaplaneVR-Authoring/new-island/art-native');A=R/'docs/audits/new-island/2026-09-20-lagoon-volume'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
runtime=R/'gates/journey-package/runtime-lagoon-volume-review-1';assert read(runtime/'visual-review.json')['result']=='PACKAGED_LAGOON_VOLUME_VISUALLY_REVIEWED'
viewed=[R/'gates/journey-package/runtime-lagoon-readability-review-1/lagoon_overhead.png']
pairs=[('original-overhead-1','lagoon_overhead'),('seabed-overhead-1','lagoon_overhead'),('seabed-oblique-1','interior_oblique'),('original-bowl-1','bowl_waterline'),('bounce-overhead-1','lagoon_overhead'),('bounce-bowl-1','bowl_waterline'),('bounce-oblique-1','interior_oblique'),('bounce-shelf-1','shelf_detail'),('original-shelf-1','shelf_detail'),('original-oblique-1','interior_oblique'),('perf-camera-1','interior_oblique'),('fresh-shelf-1','shelf_detail')]
viewed += [B/('aaa45-'+folder)/(name+'.png') for folder,name in pairs]
viewed += [B/'aaa45-bounce-motion-1'/('native-'+n+'.png') for n in ('003','021','040')]
viewed += [Path(row['path']) for row in read(runtime/'visual-review.json')['actually_viewed']]
rows=[]
for p in viewed:
 target=A/(p.parent.name+'-'+p.name);assert not target.exists();shutil.copy2(p,target);rows.append(dict(source=str(p),file=target.name,sha256=sha(target),actually_viewed=True))
folders=[('native/'+p.name,p) for p in sorted(B.glob('aaa45-*'))]+[('controls/'+p.name,p) for p in sorted((R/'gates/mcp').glob('aaa45-*')) if not p.name.endswith('checkpoint')]+[('runtime/'+p.name,p) for p in (runtime,)]+[('package/build-new-island-lagoon-volume-1',R/'gates/journey-package/build-new-island-lagoon-volume-1')]
entries=[];archive=A/'raw-evidence.zip';assert not archive.exists()
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for prefix,folder in folders:
  for p in sorted(folder.rglob('*')):
   if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc':
    name=prefix+'/'+p.relative_to(folder).as_posix();z.write(p,name);entries.append(dict(file=name,bytes=p.stat().st_size,sha256=sha(p)))
with zipfile.ZipFile(archive) as z:assert len(z.namelist())==len(entries)==len(set(z.namelist())) and z.testzip() is None
r=dict(result='AAA45_EVIDENCE_RETAINED',archive=archive.name,bytes=archive.stat().st_size,sha256=sha(archive),entries=entries,viewed_images=rows,whole_goal_accepted=False);(A/'evidence-manifest.json').write_text(json.dumps(r,indent=2)+'\n');print(len(entries),'raw entries;',len(rows),'actually viewed images')
