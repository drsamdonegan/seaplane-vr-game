from pathlib import Path
import json,hashlib,zipfile,shutil
H=Path(__file__).parent;R=H.parents[3];A=R/'docs/audits/new-island/2026-09-21-canopy-delivery';B=Path('D:/SeaplaneVR-Authoring/new-island/art-native');runtime=R/'gates/journey-package/runtime-canopy-review-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
review=read(H/'visual-review.json');viewed=[B/folder/('native-'+n+'.png') for folder,names in review['reviewed'].items() for n in names]
viewed += [B/folder/file for folder,file in review['stills'].items()]
assert read(runtime/'visual-review.json')['result']=='PACKAGED_CANOPY_VISUALLY_REVIEWED'
viewed += [runtime/(name+'.png') for name in read(runtime/'visual-review.json')['viewed']]
rows=[]
for p in viewed:
 dest=A/(p.parent.name+'-'+p.name);assert not dest.exists();shutil.copy2(p,dest);rows.append(dict(source=str(p),file=dest.name,sha256=sha(p),actually_viewed=True))
folders=[('native/'+p.name,p) for p in sorted(B.glob('aaa66-*')) if p.is_dir()]+[('control/'+p.name,p) for p in sorted((R/'gates/mcp').glob('aaa66-canopy-delivery-*')) if p.is_dir()]+[('runtime',runtime)]
entries=[];archive=A/'raw-evidence.zip';assert not archive.exists()
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
 for prefix,folder in folders:
  for p in sorted(folder.rglob('*')):
   if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc':
    name=prefix+'/'+p.relative_to(folder).as_posix();z.write(p,name);entries.append(dict(file=name,sha256=sha(p),bytes=p.stat().st_size))
 build=R/'gates/journey-package/build-new-island-canopy-1'
 for filename in ('package.json','build-process.json','build-inputs.json','cook-response.txt','build.log','build.stderr.log'):
  p=build/filename;name='package/'+filename;z.write(p,name);entries.append(dict(file=name,sha256=sha(p),bytes=p.stat().st_size))
with zipfile.ZipFile(archive) as z:
 assert len(z.namelist())==len(entries)==len(set(z.namelist()))
 for row in entries:
  with z.open(row['file']) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==row['sha256']
manifest=dict(result='AAA66_EVIDENCE_RETAINED',archive=archive.name,sha256=sha(archive),entries=entries,viewed_images=rows,whole_goal_accepted=False)
(A/'evidence-manifest.json').write_text(json.dumps(manifest,indent=2));print(dict(raw_records=len(entries),viewed=len(rows)))
