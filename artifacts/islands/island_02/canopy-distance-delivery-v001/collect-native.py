"""Retain executed native receipts and reviewed stills with explicit source hashes."""
from pathlib import Path
import json,hashlib,shutil
H=Path(__file__).parent;root=Path('D:/SeaplaneVR-Authoring/new-island/art-native');rows=[]
for run in ('aaa138-open-1','aaa138-apply-1','aaa138-routes-1','aaa138-crown-1','aaa138-overhead-1','aaa138-save-1','aaa138-close-1','aaa138-fresh-open-1','aaa138-fresh-whole-1','aaa138-fresh-close-1'):
 folder=root/run;assert folder.is_dir()
 for p in sorted(folder.iterdir()):
  if p.is_file():
   dest=H/(run+'-'+p.name);assert not dest.exists();shutil.copyfile(p,dest)
   digest=hashlib.sha256(p.read_bytes()).hexdigest();assert hashlib.sha256(dest.read_bytes()).hexdigest()==digest
   rows.append(dict(source=str(p),retained=dest.name,sha256=digest))
(H/'native-evidence.json').write_text(json.dumps(dict(result='NATIVE_EVIDENCE_RETAINED',files=rows),indent=2)+'\n')
print(len(rows),'native evidence files retained')
