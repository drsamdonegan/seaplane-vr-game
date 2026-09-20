from pathlib import Path
import json,hashlib,shutil,zipfile
H=Path(__file__).parent;R=H.parents[3];B=Path('D:/SeaplaneVR-Authoring/new-island/art-native');A=R/'docs/audits/new-island/2026-09-21-bed-apron'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
viewed=[B/a/b for a,b in [('aaa61-original-exit-1','exit.png'),('aaa61-apron-exit-1','exit.png'),('aaa61-atlas-original-exit-1','exit.png'),('aaa61-atlas-optics-exit-1','exit.png'),('aaa61-atlas-optics-arch-1','arch.png'),('aaa61-atlas-optics-aerial-1','aerial.png'),('aaa61-grazing-aerial-1','aerial.png'),('aaa61-grazing-exit-1','exit.png'),('aaa61-grazing08-exit-1','exit.png'),('aaa61-grazing08-aerial-1','aerial.png')]]
viewed += [B/'aaa61-grazing08-exit-motion-1'/f'native-{i:03d}.png' for i in [8,15,27,40]]
ledger=[]
for p in viewed:
 dest=A/(p.parent.name+'-'+p.name);assert not dest.exists();shutil.copy2(p,dest);ledger.append(dict(file=dest.name,source=str(p),sha256=sha(p),actually_viewed=True))
folders=[('native/'+p.name,p) for p in B.glob('aaa61-*') if p.is_dir()]+[('owner/'+p.name,p) for p in (R/'gates/mcp').glob('aaa61-bed-apron-*') if p.is_dir()]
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
r=dict(result='AAA61_EVIDENCE_RETAINED',archive=archive.name,sha256=sha(archive),entries=entries,viewed=ledger,static_captures=10,motion_frames=71,whole_goal_accepted=False);(A/'evidence-manifest.json').write_text(json.dumps(r,indent=2));print(dict(entries=len(entries),viewed=len(ledger),archive_bytes=archive.stat().st_size))
