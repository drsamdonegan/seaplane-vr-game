"""Retain AAA60 raw native evidence with an explicit actual-inspection ledger."""
from pathlib import Path
import json,hashlib,shutil,zipfile
H=Path(__file__).parent;R=H.parents[3];B=Path('D:/SeaplaneVR-Authoring/new-island/art-native');A=R/'docs/audits/new-island/2026-09-21-water-optics'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert read(H/'preservation.json')['result']=='WATER_EXIT_DIAGNOSTIC_PRESERVATION_PASS'
viewed=[]
def seen(run,file):viewed.append(B/run/file)
for name in ('flatunlit','flatopaque','unlitwater','blackbase','flatnormal','opaqueemission','nofog','nodistortionpass','opaqueunprojected','proberawdepth','probecolumndepth','probeopacity','probeemission','atlasoptics01','atlasopaque','atlasoptics02'):
 seen('aaa60-controlpairs-'+name+'-exit','exit.png')
seen('aaa60-no-water-exit-1','exit.png');seen('aaa60-no-water-bed-1','bed.png')
groups={
 'aaa60-atlas02-review':['inner'],
 'aaa60-atlas03-review':['exit','exit_far','home','arch'],
 'aaa60-atlas03-shelf':['aerial','shallows'],
 'aaa60-original-review':['exit','home','arch','inner'],
 'aaa60-original-shelf':['aerial','shallows'],
 'aaa60-original-shore':['shore_close'],
 'aaa60-atlas04-review':['exit','arch','oblique'],
 'aaa60-atlas05-review':['exit','arch','inner'],
 'aaa60-atlas06-review':['exit','inner','shore_close','aerial','home','arch'],
}
for prefix,views in groups.items():
 for view in views:seen(prefix+'-'+view.replace('_','-'),'home_water.png' if view=='home' else view+'.png')
motion_samples={'aaa60-atlas05-exit-motion-1':[8,15,27],'aaa60-atlas06-exit-motion-1':[0,15,27],'aaa60-atlas06-approach-motion-1':[20,40]}
for run,indices in motion_samples.items():
 for i in indices:seen(run,f'native-{i:03d}.png')
assert len(viewed)==len(set(viewed))==52
rows=[]
for p in viewed:
 dest=A/(p.parent.name+'-'+p.name);assert not dest.exists();shutil.copy2(p,dest);rows.append(dict(source=str(p),file=dest.name,sha256=sha(p),actually_viewed=True))
stills=[];motion=[]
for p in sorted(B.glob('aaa60-*/result.json')):
 r=read(p)
 if 'image' in r and Path(r['image']).exists():stills.append(dict(receipt=str(p),**r))
for run,indices in motion_samples.items():
 r=read(H/(run+'-complete.json'));assert r['result']=='WATER_EXIT2_MOTION_RESTORED';motion.append(dict(run=run,frames=r['frames'],viewed=indices))
folders=[('native/'+p.name,p) for p in sorted(B.glob('aaa60-*')) if p.is_dir()]+[('owner/'+p.name,p) for p in sorted((R/'gates/mcp').glob('aaa60-water-exit-native-*')) if p.is_dir()]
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
manifest=dict(result='AAA60_OPTICS_EVIDENCE_RETAINED',archive=archive.name,sha256=sha(archive),entries=entries,viewed_images=rows,motion=motion,static_captures=len(stills),static_receipts=stills,diagnostic_controls=14,art_candidates=6,whole_goal_accepted=False)
(A/'evidence-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');print(json.dumps(dict(records=len(entries),viewed=len(rows),static=len(stills),motion_frames=sum(r['frames'] for r in motion),archive_bytes=archive.stat().st_size)))
