"""Retain actual native evidence and distinguish captured from inspected frames."""
from pathlib import Path
import json,hashlib,shutil,zipfile
H=Path(__file__).parent;R=H.parents[3];B=Path('D:/SeaplaneVR-Authoring/new-island/art-native');A=R/'docs/audits/new-island/2026-09-20-water-exit'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert read(H/'preservation.json')['result']=='WATER_EXIT_DIAGNOSTIC_PRESERVATION_PASS'
controls=read(H/'controls.json');pairs=[];viewed=[]
for name in ['Original',*controls]:
 for view in ('exit','exit_far'):
  run='aaa59-controlpairs-'+name.lower()+'-'+view.replace('_','-');r=read(B/run/'result.json');assert r['selected']==name and Path(r['image']).exists();pairs.append(r)
  if view=='exit' or name in ('Original','Unprojected','ColumnOptics'):viewed.append(Path(r['image']))
(H/'pairs-captured.json').write_text(json.dumps(pairs,indent=2)+'\n')
motion=read(H/'aaa59-original-exit-motion-1-complete.json');assert motion['result']=='WATER_EXIT1_MOTION_RESTORED' and motion['frames']==71
samples=[0,8,15,27,55]
viewed += [B/'aaa59-original-exit-motion-1'/f'native-{i:03d}.png' for i in samples]+[H/'cube-thumbnail.png']
rows=[]
for p in viewed:
 dest=A/(p.parent.name+'-'+p.name);assert not dest.exists();shutil.copy2(p,dest);rows.append(dict(source=str(p),file=dest.name,sha256=sha(p),actually_viewed=True))
folders=[('native/'+p.name,p) for p in sorted(B.glob('aaa59-*')) if p.is_dir()]+[('owner/'+p.name,p) for p in sorted((R/'gates/mcp').glob('aaa59-water-exit-native-*')) if p.is_dir()]
entries=[];archive=A/'raw-evidence.zip';assert not archive.exists()
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
 for prefix,folder in folders:
  for p in sorted(folder.rglob('*')):
   if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc':
    name=prefix+'/'+p.relative_to(folder).as_posix();z.write(p,name);entries.append(dict(file=name,sha256=sha(p),bytes=p.stat().st_size))
with zipfile.ZipFile(archive) as z:
 assert len(z.namelist())==len(entries)==len(set(z.namelist()))
 for row in entries:
  with z.open(row['file']) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==row['sha256']
manifest=dict(result='AAA59_DIAGNOSTIC_EVIDENCE_RETAINED',archive=archive.name,sha256=sha(archive),entries=entries,viewed_images=rows,motion=dict(frames=71,viewed=samples),static_captures=len(pairs),controls=len(controls),whole_goal_accepted=False)
(A/'evidence-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');print(json.dumps(dict(records=len(entries),viewed=len(rows),motion_frames=71,archive_bytes=archive.stat().st_size)))
