"""Retain and hash-check executed source/native and packaged review evidence."""
from pathlib import Path
import hashlib,json,shutil,zipfile
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;A=R/'docs/audits/new-island/2026-09-19-shore-finish';B=Path('D:/SeaplaneVR-Authoring/new-island');run=R/'gates/journey-package/runtime-shore-finish-review-1';build=R/'gates/journey-package/build-new-island-shore-finish-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert read(H/'package-reverified.json')['result']=='CURRENT_ARCHIVE_SOURCE_COOK_REVERIFIED'
assert read(run/'startup-contract.json')['result']=='PASS'
assert read(run/'metrics.json')['result']=='PACKAGED_FIXED_CAMERA_METRICS_VERIFIED'
copies=[]
def copy(p,name):
 shutil.copy2(p,A/name);copies.append(dict(source=str(p),retained=name,sha256=sha(p)))
for name in ['source-manifest.json','saved-manifest.json','native-fidelity-review.json','patch-diagnosis.json','contacts.json','visual-review.json','material-graph-delta.json','wet-config.json','package-reverified.json','island-cook-verification.json','launcher-selection.json']:
 copy(H/name,name)
for name in ['metrics.json','startup-contract.json','result.json']:copy(run/name,'packaged-'+name)
for v in read(run/'review-plan.json')['views']:copy(run/(v['name']+'.png'),'packaged-'+v['name']+'.png')
for folder,view,name in [('aaa12-shore1-baseline-shore','shore_detail','before-shore'),('aaa12-shore3-slope-shore','shore_detail','after-shore'),('aaa12-shore1-wet-camp','camp_arrival','before-slope-camp'),('aaa12-shore3-slope-camp','camp_arrival','after-slope-camp'),('aaa12-shore3-reopened-camp','camp_arrival','reopened-camp')]:copy(B/'art-native'/folder/(view+'.png'),name+'.png')
files={}
def include(p,name):
 assert name not in files;files[name]=p
for folder in sorted((B/'art-native').glob('aaa12-shore*')):
 for p in folder.rglob('*'):
  if p.is_file():include(p,'native/'+p.relative_to(B/'art-native').as_posix())
for folder in sorted((R/'gates/mcp').glob('aaa12-shore-finish-*')):
 for p in folder.rglob('*'):
  if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc' and p.name not in ('checkpoint-head-verified.json','commit-scope.json'):include(p,'controls/'+folder.name+'/'+p.relative_to(folder).as_posix())
for p in run.rglob('*'):
 if p.is_file() and (p.parent==run or p.suffix=='.csv' or p.name=='commands.txt'):include(p,'runtime/'+p.relative_to(run).as_posix())
for p in build.iterdir():
 if p.is_file():include(p,'build/'+p.name)
target=A/'native-build-runtime-evidence.zip';assert not target.exists();rows=[]
with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED,compresslevel=3,allowZip64=True) as z:
 for name,p in sorted(files.items()):z.write(p,name);rows.append(dict(path=name,source=str(p),sha256=sha(p),bytes=p.stat().st_size))
with zipfile.ZipFile(target) as z:
 assert set(z.namelist())==set(files)
 for row in rows:
  with z.open(row['path']) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==row['sha256']
for row in copies:assert sha(A/row['retained'])==row['sha256']
proof=dict(result='ALL_RETAINED_EVIDENCE_BYTES_VERIFIED',archive=target.name,sha256=sha(target),bytes=target.stat().st_size,entries=rows,copies=copies)
(A/'evidence-manifest.json').write_text(json.dumps(proof,indent=2)+'\n');print(json.dumps(dict(result=proof['result'],entries=len(rows),bytes=proof['bytes'],copied_files=len(copies))))
