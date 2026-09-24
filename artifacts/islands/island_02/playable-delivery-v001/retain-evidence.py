"""Retain byte-exact current package receipts, review images and native CSV evidence."""
from pathlib import Path
import hashlib,json,shutil,zipfile
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
A=R/'docs/audits/new-island/2026-09-19-playable-delivery';C=R/'gates/mcp/aaa08-cove-delivery-native-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert read(H/'package-reverified.json')['result']=='CURRENT_ARCHIVE_SOURCE_COOK_REVERIFIED'
run=R/'gates/journey-package/runtime-cove-review-2';metrics=read(run/'metrics.json');assert len(metrics['views'])==8
copies={}
for name in ['whole_island','lagoon_overhead','offshore_approach','arch_passage','inner_wall','camp_arrival','beach_to_water','canopy_detail']:
 src=run/(name+'.png');dst=A/(name+'.png');assert not dst.exists();shutil.copyfile(src,dst);assert sha(src)==sha(dst);copies[dst.name]=sha(dst)
for src,name in [(run/'metrics.json','runtime-metrics.json'),(H/'package-reverified.json','package-reverified.json'),(H/'island-cook-verification.json','island-cook-verification.json')]:
 dst=A/name;assert not dst.exists();shutil.copyfile(src,dst)
raw=[]
for folder in [R/'gates/journey-package/build-new-island-cove-integrated-1',R/'gates/journey-package/startup-new-island-cove-integrated-1',run]:
 raw.extend(p for p in folder.rglob('*') if p.is_file() and 'User' not in p.relative_to(folder).parts)
raw.extend((run/'User/Saved/Profiling/CSV').glob('*.csv'))
for name in ['runtime-cove-camera-pilot-1','runtime-cove-review-1']:
 folder=R/'gates/journey-package'/name
 raw.extend(folder/p for p in ['launch.json','result.json','cancelled.json'] if (folder/p).exists())
raw.extend(C/p for p in ['protected-before.json','unrelated-before.json','unrelated-preservation.json','build.ps1','preserve-local-edits.ps1','launch.ps1','editor-process.json'])
for name in ['aaa08-cove1-open-1','aaa08-cove1-promote-1','aaa08-cove1-close-session-1']:
 folder=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/name
 raw.extend(folder/p for p in ['result.json','executed-helper.py'] if (folder/p).exists())
archive=A/'native-build-runtime-evidence.zip';assert not archive.exists();entries=[]
with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for p in sorted(set(raw)):
  name=('workspace/'+p.relative_to(R).as_posix()) if p.is_relative_to(R) else ('authoring/'+p.relative_to(Path('D:/SeaplaneVR-Authoring/new-island')).as_posix())
  z.write(p,name);entries.append(dict(path=name,sha256=sha(p),bytes=p.stat().st_size))
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None
 for e in entries:assert hashlib.sha256(z.read(e['path'])).hexdigest()==e['sha256']
(A/'evidence-manifest.json').write_text(json.dumps(dict(result='EVIDENCE_BYTES_VERIFIED',images=copies,archive=dict(path=archive.name,sha256=sha(archive),entries=entries)),indent=2))
print(json.dumps(dict(images=len(copies),raw_files=len(entries),archive_bytes=archive.stat().st_size)))
