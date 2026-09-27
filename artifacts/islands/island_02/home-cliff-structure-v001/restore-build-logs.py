"""After successful cook, retain generated logs and restore the two protected logs."""
from pathlib import Path
import hashlib,json,shutil
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert read(R/'gates/journey-package/build-home-cliff-structure-1/package.json')['result']=='PASS'
protected=read(H/'protected-current.json');prefix='unreal/SeaplaneVR/Build/Windows/FileOpenOrder/'
changed=[p for p,d in protected.items() if sha(R/p)!=d]
assert set(changed)<={prefix+'CookerOpenOrder.log',prefix+'EditorOpenOrder.log'},changed
rows=[]
for name in ['CookerOpenOrder.log','EditorOpenOrder.log']:
 target=R/prefix/name;backup=H/'protected-build-logs'/name;generated=backup.with_name(name+'.generated')
 assert sha(backup)==protected[prefix+name] and not generated.exists()
 shutil.copyfile(target,generated);shutil.copyfile(backup,target)
 rows.append(dict(file=prefix+name,restored_sha256=sha(target),generated_sha256=sha(generated)))
for p,d in protected.items():assert sha(R/p)==d,p
(H/'protected-restored.json').write_text(json.dumps(dict(result='ALL_PROTECTED_FILES_EXACT',count=len(protected),generated_logs=rows),indent=2)+'\n')
print('Restored two generated order logs; all',len(protected),'protected files exact.')
