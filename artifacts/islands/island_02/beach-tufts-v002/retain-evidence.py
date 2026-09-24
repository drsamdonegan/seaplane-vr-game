"""Retain actual inspected images and raw controls, including rejected attempts."""
from pathlib import Path
import json,zipfile,hashlib,shutil
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;B=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def retain(number,audit,viewed,extra):
 A=R/'docs/audits/new-island'/audit;entries=[];rows=[];archive=A/'raw-evidence.zip';assert not archive.exists()
 for src in dict.fromkeys(viewed):
  src=Path(src);name=src.parent.name+'-'+src.name;dest=A/name;shutil.copy2(src,dest)
  rows.append(dict(source=str(src),file=name,sha256=sha(dest),actually_viewed=True))
 folders=[('native/'+p.name,p) for p in sorted(B.glob('aaa'+number+'-*'))]
 folders += [('controls/'+p.name,p) for p in sorted((R/'gates/mcp').glob('aaa'+number+'-*')) if not p.name.endswith('checkpoint')]
 folders += extra
 with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
  for prefix,folder in folders:
   for p in sorted(folder.rglob('*')):
    if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc':
     name=prefix+'/'+p.relative_to(folder).as_posix();z.write(p,name);entries.append(dict(file=name,bytes=p.stat().st_size,sha256=sha(p)))
 with zipfile.ZipFile(archive) as z:assert len(z.namelist())==len(entries) and len(set(z.namelist()))==len(entries) and z.testzip() is None
 result=dict(result='AAA'+number+'_EVIDENCE_RETAINED',archive=archive.name,bytes=archive.stat().st_size,sha256=sha(archive),entries=entries,viewed_images=rows,whole_goal_accepted=False)
 (A/'evidence-manifest.json').write_text(json.dumps(result,indent=2)+'\n');print(number,len(entries),'raw entries;',len(rows),'actually viewed images')
water=H.with_name('water-radiance-v001');review=read(water/'visual-review.json')
retain('42','2026-09-20-water-radiance',[x['path'] for x in review['actually_viewed']],[])
runtime=R/'gates/journey-package/runtime-beach-tufts-review-1'
assert read(runtime/'visual-review.json')['result']=='PACKAGED_BEACH_TUFTS_VISUALLY_REVIEWED'
viewed=[x['path'] for x in read(H/'visual-review.json')['actually_viewed']]
viewed += [str(B/p) for p in read(H.with_name('beach-tufts-v001')/'visual-review.json')['actually_viewed']]
viewed += [read(H/'fresh-render-proof.json')['actually_viewed']]
viewed += [x['path'] for x in read(runtime/'visual-review.json')['actually_viewed']]
retain('43','2026-09-20-beach-tufts',viewed,[('runtime/'+runtime.name,runtime),('package/build-new-island-beach-tufts-1',R/'gates/journey-package/build-new-island-beach-tufts-1')])
