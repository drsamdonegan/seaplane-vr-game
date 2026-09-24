from pathlib import Path
import json,zipfile,hashlib,shutil
H=Path(__file__).parent;R=H.parents[3];B=Path('D:/SeaplaneVR-Authoring/new-island/art-native');A=R/'docs/audits/new-island/2026-09-20-camp-cloth';runtime=R/'gates/journey-package/runtime-camp-cloth-review-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert read(runtime/'visual-review.json')['result']=='PACKAGED_CAMP_CLOTH_VISUALLY_REVIEWED'
viewed=[B/p for p in read(H/'visual-review.json')['viewed']]
viewed += [Path(row['path']) for row in read(runtime/'visual-review.json')['actually_viewed']]
rows=[]
for p in viewed:
 target=A/(p.parent.name+'-'+p.name);assert not target.exists();shutil.copy2(p,target);rows.append(dict(source=str(p),file=target.name,sha256=sha(target),actually_viewed=True))
folders=[('native/'+p.name,p) for glob in ('aaa55-*',) for p in sorted(B.glob(glob))]
folders += [('controls/'+p.name,p) for glob in ('aaa55-*',) for p in sorted((R/'gates/mcp').glob(glob)) if not p.name.endswith('checkpoint')]
folders += [('runtime/'+runtime.name,runtime),('package/build-new-island-camp-cloth-2',R/'gates/journey-package/build-new-island-camp-cloth-2')]
timing=B/'aaa55-camp-timing-1'
for phase in read(timing/'result.json')['phases']:
 src=Path(phase['csv']);dst=timing/src.name
 assert not dst.exists();shutil.copy2(src,dst);assert sha(src)==sha(dst)
entries=[];archive=A/'raw-evidence.zip';assert not archive.exists()
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for prefix,folder in folders:
  for p in sorted(folder.rglob('*')):
   if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc':
    name=prefix+'/'+p.relative_to(folder).as_posix();z.write(p,name);entries.append(dict(file=name,bytes=p.stat().st_size,sha256=sha(p)))
with zipfile.ZipFile(archive) as z:
 assert len(z.namelist())==len(entries)==len(set(z.namelist()))
 for row in entries:
  with z.open(row['file']) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==row['sha256']
(A/'evidence-manifest.json').write_text(json.dumps(dict(result='AAA55_EVIDENCE_RETAINED',archive=archive.name,sha256=sha(archive),entries=entries,viewed_images=rows,whole_goal_accepted=False),indent=2))
print(len(entries),'raw records;',len(rows),'actually viewed images; archive hashes verified')
