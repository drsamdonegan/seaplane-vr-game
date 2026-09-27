"""Preserve generated logs and restore the two exact prebuild files."""
from pathlib import Path
import json,hashlib,shutil,os
H=Path(__file__).parent;R=H.parents[3]
rows=json.loads((H/'protected-current.json').read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
records=[]
for path,digest in rows.items():
 f=R/path
 if path.endswith('OpenOrder.log') and sha(f)!=digest:
  backup=H/'protected-build-logs'/f.name;assert sha(backup)==digest
  generated=H/('postcook-'+f.name);assert not generated.exists();shutil.copy2(f,generated)
  temp=f.with_suffix(f.suffix+'.aaa219-restored');assert not temp.exists();shutil.copy2(backup,temp);assert sha(temp)==digest
  os.replace(temp,f);records.append(dict(file=path,generated=str(generated),generated_sha256=sha(generated),restored_sha256=sha(f)))
 assert sha(f)==digest,path
(H/'protected-restored.json').write_text(json.dumps(dict(result='ALL27_CURRENT_PROTECTED_FILES_EXACT',files=rows,generated_logs=records),indent=2))
print('Current protected files, including audio, retained exactly.')
