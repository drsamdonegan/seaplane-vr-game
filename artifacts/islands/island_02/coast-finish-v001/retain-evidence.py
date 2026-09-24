"""Retain raw attempts and explicitly identified reviewed images without claiming unseen frames."""
from pathlib import Path
import json,hashlib,zipfile,shutil
H=Path(__file__).parent;R=H.parents[3];A=R/'docs/audits/new-island/2026-09-21-integrated-delivery';B=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
native=read(H/'visual-review.json');viewed=[B/folder/name for folder,name in native['stills'].items()]
runtime=R/'gates/journey-package/runtime-integrated-review-2';motion=runtime.with_name('runtime-integrated-motion-2');rejected=runtime.with_name('runtime-integrated-review-1')
assert read(runtime/'visual-review.json')['result']=='PACKAGED_INTEGRATED_VISUALLY_REVIEWED'
assert read(motion/'visual-review.json')['result']=='PACKAGED_MOTION_SAMPLES_REVIEWED'
bulk=runtime.with_name('runtime-integrated-motion-1')
for folder in (runtime,motion,rejected,bulk):viewed += [folder/(name+'.png') for name in read(folder/'visual-review.json')['viewed']]
rows=[]
for p in viewed:
 dest=A/(p.parent.name+'-'+p.name);assert not dest.exists();shutil.copy2(p,dest);rows.append(dict(source=str(p),file=dest.name,sha256=sha(p),actually_viewed=True))
folders=[('native/'+p.name,p) for p in sorted(B.glob('aaa75-*')) if p.is_dir()]
folders += [('control/'+p.name,p) for p in sorted((R/'gates/mcp').glob('aaa75-*')) if p.is_dir()]
folders += [('play/'+p.name,p) for p in sorted(Path('D:/SeaplaneVR-Authoring/environment-gates/native').glob('aaa75-*')) if p.is_dir()]
folders += [(p.name,p) for p in (rejected,runtime,motion,bulk)]
entries=[];archive=A/'raw-evidence.zip';assert not archive.exists()
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
 for prefix,folder in folders:
  for p in sorted(folder.rglob('*')):
   if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc':
    name=prefix+'/'+p.relative_to(folder).as_posix();z.write(p,name);entries.append(dict(file=name,sha256=sha(p),bytes=p.stat().st_size))
 for number in (1,2):
  folder=R/f'gates/journey-package/build-new-island-integrated-{number}'
  for filename in ('package.json','build-process.json','build-inputs.json','cook-response.txt','staged-files.json','build.log','build.stderr.log'):
   p=folder/filename;name=f'package{number}/'+filename;z.write(p,name);entries.append(dict(file=name,sha256=sha(p),bytes=p.stat().st_size))
with zipfile.ZipFile(archive) as z:
 assert len(z.namelist())==len(entries)==len(set(z.namelist()))
 for row in entries:
  with z.open(row['file']) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==row['sha256']
(A/'evidence-manifest.json').write_text(json.dumps(dict(result='AAA75_EVIDENCE_RETAINED',archive=archive.name,sha256=sha(archive),entries=entries,viewed_images=rows,whole_goal_accepted=False),indent=2)+'\n')
print(json.dumps(dict(raw_records=len(entries),viewed=len(rows),archive_bytes=archive.stat().st_size)))
