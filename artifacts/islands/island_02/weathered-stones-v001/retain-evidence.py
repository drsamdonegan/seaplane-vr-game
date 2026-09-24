from pathlib import Path
import json,hashlib,shutil,zipfile
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;B=Path('D:/SeaplaneVR-Authoring/new-island');A=R/'docs/audits/new-island/2026-09-20-weathered-stones';runtime=R/'gates/journey-package/runtime-weathered-stones-review-1'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
viewed=[]
for when in ('before','after'):
 for name,view in [('shelf','shelf_detail'),('close','stone_close'),('beach','beach_to_water')]:
  p=B/'art-native'/f'aaa36-{when}-{name}-1'/(view+'.png');dest=A/f'{when}-{view}.png';shutil.copyfile(p,dest);viewed.append(dest.name)
for n in (3,21,40):
 p=B/'art-native/aaa36-motion-1'/f'native-{n:03d}.png';dest=A/f'motion-{n:03d}.png';shutil.copyfile(p,dest);viewed.append(dest.name)
for name in ('stone_close','reef_close','beach_to_water'):
 p=runtime/(name+'.png');dest=A/('packaged-'+name+'.png');shutil.copyfile(p,dest);viewed.append(dest.name)
rows=[];archive=A/'native-package-evidence.zip';assert not archive.exists()
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as z:
 def add(p,name):
  z.write(p,name);rows.append(dict(name=name,sha256=sha(p),bytes=p.stat().st_size))
 for folder in sorted((B/'art-native').glob('aaa36-*')):
  for p in sorted(folder.rglob('*')):
   if p.is_file():add(p,'native/'+folder.name+'/'+p.relative_to(folder).as_posix())
 for name in ('aaa36-weathered-source-1','aaa36-weathered-native-1','aaa36-weathered-fresh-1','aaa36-weathered-stones-package-1'):
  folder=R/'gates/mcp'/name
  for p in sorted(folder.rglob('*')):
   if p.is_file():add(p,'controls/'+name+'/'+p.relative_to(folder).as_posix())
 for p in sorted(runtime.rglob('*')):
  if p.is_file() and (p.suffix in ('.json','.csv','.png') or p.name in ('game.log','commands.txt')):add(p,'runtime/'+p.relative_to(runtime).as_posix())
 for name in ('build-process.json','package.json','build.stderr.log'):
  p=R/'gates/journey-package/build-new-island-weathered-stones-2'/name
  if p.exists():add(p,'package/'+name)
 p=R/'gates/journey-package/build-new-island-weathered-stones-1/build-process.json';add(p,'failed-launch/build-process.json')
with zipfile.ZipFile(archive) as z:
 for row in rows:assert hashlib.sha256(z.read(row['name'])).hexdigest()==row['sha256']
proof=dict(result='NATIVE_PACKAGE_EVIDENCE_RETAINED',raw_entries=rows,archive_sha256=sha(archive),archive_bytes=archive.stat().st_size,viewed_images={name:sha(A/name) for name in viewed},full_motion_visually_certified=False,whole_goal_accepted=False)
(A/'evidence-manifest.json').write_text(json.dumps(proof,indent=2)+'\n');print(json.dumps(dict(entries=len(rows),viewed=len(viewed),bytes=proof['archive_bytes'])))
