from pathlib import Path
import json,hashlib,shutil,zipfile
H=Path(__file__).parent;R=H.parents[3];B=Path('D:/SeaplaneVR-Authoring/new-island/art-native');A=R/'docs/audits/new-island/2026-09-21-water-mouth'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
viewed=[B/a/b for a,b in [('aaa62-grazing08-mouth-1','mouth.png'),('aaa62-noboth-mouth-1','mouth.png'),('aaa62-noreflections-mouth-1','mouth.png'),('aaa62-mouthblend01-mouth-1','mouth.png'),('aaa62-mouthblend02-mouth-1','mouth.png'),('aaa62-mouthblend02-aerial-1','aerial.png'),('aaa62-mouthblend02-exit-1','exit.png')]]
viewed += [B/'aaa62-mouthblend02-exit-motion-1'/f'native-{i:03d}.png' for i in [8,15,22,27]]
viewed += [B/'aaa62-mouthblend02-approach-motion-1'/f'native-{i:03d}.png' for i in [5,14,23,36]]
for material,views in [('mouthblend02',['shore','shallows','inner','overhead','home']),('baseline',['home','overhead','shore','shallows'])]:
 for v in views:viewed.append(B/f'aaa62-{material}-{v}-1'/('home_water.png' if v=='home' else v+'.png'))
viewed += [B/'aaa62-mouthblend02-shore-2'/'shore.png',B/'aaa62-mouthblend02-home-2'/'home_water.png',B/'aaa62-mouthblend02-exit-fresh-1'/'exit.png']
ledger=[]
for p in viewed:
 dest=A/(p.parent.name+'-'+p.name);assert not dest.exists();shutil.copy2(p,dest);ledger.append(dict(file=dest.name,source=str(p),sha256=sha(p),actually_viewed=True))
folders=[('native/'+p.name,p) for p in B.glob('aaa62-*') if p.is_dir()]+[('owner/'+p.name,p) for p in (R/'gates/mcp').glob('aaa62-water-mouth-native-*') if p.is_dir()]
archive=A/'raw-evidence.zip';assert not archive.exists();entries=[]
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
 for prefix,folder in folders:
  for p in sorted(folder.rglob('*')):
   if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc':
    name=prefix+'/'+p.relative_to(folder).as_posix();z.write(p,name);entries.append(dict(file=name,sha256=sha(p),bytes=p.stat().st_size))
with zipfile.ZipFile(archive) as z:
 assert len(z.namelist())==len(set(z.namelist()))==len(entries)
 for row in entries:
  with z.open(row['file']) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==row['sha256']
r=dict(result='AAA62_EVIDENCE_RETAINED',archive=archive.name,sha256=sha(archive),entries=entries,viewed=ledger,static_captures=19,motion_frames=128,whole_goal_accepted=False);(A/'evidence-manifest.json').write_text(json.dumps(r,indent=2));print(dict(entries=len(entries),viewed=len(ledger),archive_bytes=archive.stat().st_size))
