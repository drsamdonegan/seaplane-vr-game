"""Retain the saved reflection repair, failures and independently verified package evidence."""
from pathlib import Path
import hashlib,json,shutil,zipfile
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
A=R/'docs/audits/new-island/2026-09-19-playable-delivery';B=Path('D:/SeaplaneVR-Authoring/new-island')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert read(H/'reflection-package-reverified.json')['result']=='CURRENT_ARCHIVE_SOURCE_COOK_REVERIFIED'
run=R/'gates/journey-package/runtime-cove-reflection-review-1';metrics=read(run/'metrics.json')
assert read(run/'result.json')['exit_code']==0 and len(metrics['views'])==8
copies={}
for name in ['whole_island','lagoon_overhead','offshore_approach','arch_passage','inner_wall','camp_arrival','beach_to_water','canopy_detail']:
 src=run/(name+'.png');dst=A/('reflection-'+name+'.png');assert not dst.exists();shutil.copyfile(src,dst);assert sha(src)==sha(dst);copies[dst.name]=sha(dst)
for src,name in [(run/'metrics.json','reflection-runtime-metrics.json'),(run/'startup-contract.json','reflection-startup-contract.json'),*[ (H/n,n) for n in ['reflection-package-reverified.json','reflection-cook-verification.json','reflection-manifest.json','reflection-build-action.json','launcher-reflection-selection.json','launcher-reflection-dry-run.json'] ]]:
 dst=A/name;assert not dst.exists();shutil.copyfile(src,dst);assert sha(src)==sha(dst);copies[dst.name]=sha(dst)
raw=[]
for folder in [R/'gates/journey-package/build-new-island-cove-reflections-1',run]:
 raw.extend(p for p in folder.rglob('*') if p.is_file() and 'User' not in p.relative_to(folder).parts)
raw.extend((run/'User/Saved/Profiling/CSV').glob('*.csv'))
for name in ['aaa08-cove-reflection-native-1','aaa08-cove-reflection-reopen-1','aaa08-cove-reflection-package-1']:
 folder=R/'gates/mcp'/name
 raw.extend(p for p in folder.iterdir() if p.is_file())
for name in ['aaa08-cove1-reflection-inspect-1','aaa08-cove1-reflection-status-1','aaa08-cove1-reflection-save-1','aaa08-cove1-reflection-reopened-1','aaa08-cove1-reflection-session-close-1']:
 folder=B/'art-native'/name
 assert folder.is_dir(),folder
 raw.extend(p for p in folder.iterdir() if p.is_file())
raw.extend(p for p in (B/'native/aaa08-cove1-reflection-editor-close-1').iterdir() if p.is_file())
archive=A/'reflection-build-runtime-evidence.zip';assert not archive.exists();entries=[]
with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for p in sorted(set(raw)):
  name=('workspace/'+p.relative_to(R).as_posix()) if p.is_relative_to(R) else ('authoring/'+p.relative_to(B).as_posix())
  z.write(p,name);entries.append(dict(path=name,sha256=sha(p),bytes=p.stat().st_size))
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None
 for e in entries:assert hashlib.sha256(z.read(e['path'])).hexdigest()==e['sha256']
(A/'reflection-evidence-manifest.json').write_text(json.dumps(dict(result='EVIDENCE_BYTES_VERIFIED',copies=copies,archive=dict(path=archive.name,sha256=sha(archive),entries=entries)),indent=2))
print(json.dumps(dict(copies=len(copies),raw_files=len(entries),archive_bytes=archive.stat().st_size)))
