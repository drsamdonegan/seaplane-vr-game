from pathlib import Path
import json,hashlib,shutil,zipfile
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;B=Path('D:/SeaplaneVR-Authoring/new-island');A=R/'docs/audits/new-island/2026-09-20-sediment-mosaic';runtime=R/'gates/journey-package/runtime-sediment-mosaic-review-1'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
viewed=[]
# Every copied image below has been actually inspected, not merely generated.
for folder,view in [('aaa37-before-close-1','shore_detail'),('aaa37-before-beach-1','beach_detail'),('aaa37-before-broad-1','reef_broad'),('aaa37-after-close-1','shore_detail'),('aaa37-after-beach-1','beach_detail'),('aaa37-after-shelf-1','reef_close'),('aaa37-after2-close-1','shore_detail'),('aaa37-after2-beach-1','beach_detail'),('aaa37-after2-broad-1','reef_broad'),('aaa37-after3-close-1','shore_detail'),('aaa37-after3-beach-1','beach_detail'),('aaa37-after3-broad-1','reef_broad')]:
 p=B/'art-native'/folder/(view+'.png');dest=A/(folder+'.png');shutil.copyfile(p,dest);viewed.append(dest.name)
for run,ns in [('aaa37-motion-1',(3,21,39)),('aaa37-motion-3',(3,21,40))]:
 for n in ns:
  p=B/'art-native'/run/f'native-{n:03d}.png';dest=A/f'{run}-{n:03d}.png';shutil.copyfile(p,dest);viewed.append(dest.name)
for name in ('stone_close','reef_broad','beach_detail'):
 p=runtime/(name+'.png');dest=A/('packaged-'+name+'.png');shutil.copyfile(p,dest);viewed.append(dest.name)
rows=[];archive=A/'native-package-evidence.zip';assert not archive.exists()
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as z:
 def add(p,name):
  z.write(p,name);rows.append(dict(name=name,sha256=sha(p),bytes=p.stat().st_size))
 for folder in sorted((B/'art-native').glob('aaa37-*')):
  for p in sorted(folder.rglob('*')):
   if p.is_file():add(p,'native/'+folder.name+'/'+p.relative_to(folder).as_posix())
 for name in ('aaa37-sediment-native-1','aaa37-sediment-fresh-1','aaa37-sediment-mosaic-package-1'):
  folder=R/'gates/mcp'/name
  for p in sorted(folder.rglob('*')):
   if p.is_file():add(p,'controls/'+name+'/'+p.relative_to(folder).as_posix())
 for p in sorted(runtime.rglob('*')):
  if p.is_file() and (p.suffix in ('.json','.csv','.png') or p.name in ('game.log','commands.txt')):add(p,'runtime/'+p.relative_to(runtime).as_posix())
 for name in ('build-process.json','package.json','build.stderr.log'):
  p=R/'gates/journey-package/build-new-island-sediment-mosaic-1'/name
  if p.exists():add(p,'package/'+name)
with zipfile.ZipFile(archive) as z:
 for row in rows:assert hashlib.sha256(z.read(row['name'])).hexdigest()==row['sha256']
proof=dict(result='NATIVE_PACKAGE_EVIDENCE_RETAINED',raw_entries=rows,archive_sha256=sha(archive),archive_bytes=archive.stat().st_size,viewed_images={name:sha(A/name) for name in viewed},full_motion_visually_certified=False,whole_goal_accepted=False)
(A/'evidence-manifest.json').write_text(json.dumps(proof,indent=2)+'\n');print(json.dumps(dict(entries=len(rows),viewed=len(viewed),bytes=proof['archive_bytes'])))
