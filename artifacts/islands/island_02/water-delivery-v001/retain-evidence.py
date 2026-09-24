"""Archive raw review receipts and only label the images actually inspected."""
from pathlib import Path
import json,hashlib,zipfile,shutil
H=Path(__file__).parent;R=H.parents[3];A=R/'docs/audits/new-island/2026-09-20-water-delivery';B=Path('D:/SeaplaneVR-Authoring/new-island/art-native');runtime=R/'gates/journey-package/runtime-water-exterior-review-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
viewed=[]
for name in ('original','exterior04live'):
 for view in ('home','arch','aerial','oblique','exit'):viewed.append(B/('aaa58-freshpairs-'+name+'-'+view)/(('home_water' if view=='home' else view)+'.png'))
viewed.extend([B/'aaa58-home04-warm-1/home_water.png',B/'aaa58-home-original-warm-2/home_water.png',B/'aaa58-water-reopened-arch-1/arch.png'])
runs=[]
for row in read(H/'visual-review.json')['motion']:
 run=row['run'];receipt=read(H/(run+'-complete.json'));assert receipt['result']=='WATER_DELIVERY1_MOTION_RESTORED' and receipt['frames']==row['frames'];runs.append(row)
 for i in row['viewed']:viewed.append(B/run/f'native-{i:03d}.png')
assert read(runtime/'visual-review.json')['result']=='PACKAGED_WATER_EXTERIOR_VISUALLY_REVIEWED'
for name in read(runtime/'visual-review.json')['viewed']:viewed.append(runtime/(name+'.png'))
rows=[]
for p in viewed:
 dest=A/(p.parent.name+'-'+p.name);assert not dest.exists();shutil.copy2(p,dest);rows.append(dict(source=str(p),file=dest.name,sha256=sha(p),actually_viewed=True,valid_comparison=p!=B/'aaa58-freshpairs-exterior04live-home/home_water.png'))
folders=[('native/'+p.name,p) for p in sorted(B.glob('aaa58-*')) if p.is_dir()]+[('control/'+p.name,p) for p in sorted((R/'gates/mcp').glob('aaa58-water-delivery-*')) if p.is_dir()]+[('runtime',runtime)]
entries=[];archive=A/'raw-evidence.zip';assert not archive.exists()
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
 for prefix,folder in folders:
  for p in sorted(folder.rglob('*')):
   if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc':
    name=prefix+'/'+p.relative_to(folder).as_posix();z.write(p,name);entries.append(dict(file=name,sha256=sha(p),bytes=p.stat().st_size))
 build=R/'gates/journey-package/build-new-island-water-exterior-1'
 for filename in ('package.json','build-process.json','build-inputs.json','cook-response.txt','build.log','build.stderr.log'):
  p=build/filename;name='package/'+filename;z.write(p,name);entries.append(dict(file=name,sha256=sha(p),bytes=p.stat().st_size))
with zipfile.ZipFile(archive) as z:
 assert len(z.namelist())==len(entries)==len(set(z.namelist()))
 for row in entries:
  with z.open(row['file']) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==row['sha256']
manifest=dict(result='AAA58_EVIDENCE_RETAINED',archive=archive.name,sha256=sha(archive),entries=entries,viewed_images=rows,motion=runs,whole_goal_accepted=False)
(A/'evidence-manifest.json').write_text(json.dumps(manifest,indent=2));print(json.dumps(dict(raw_records=len(entries),viewed=len(rows),motion_frames=sum(r['frames'] for r in runs))))
