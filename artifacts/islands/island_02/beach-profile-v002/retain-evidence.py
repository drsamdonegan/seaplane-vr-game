"""Retain actual source/native/build/runtime receipts and verify every archive byte."""
from pathlib import Path
import hashlib,json,shutil,zipfile
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;A=R/'docs/audits/new-island/2026-09-19-beach-profile';B=Path('D:/SeaplaneVR-Authoring/new-island');run=R/'gates/journey-package/runtime-beach-profile-review-2';build=R/'gates/journey-package/build-new-island-beach-profile-2'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert read(H/'package-reverified.json')['result']=='CURRENT_ARCHIVE_SOURCE_COOK_REVERIFIED';assert read(run/'metrics.json')['result']=='PACKAGED_FIXED_CAMERA_METRICS_VERIFIED';assert read(run/'startup-contract.json')['result']=='PASS'
copies=[]
def copy(p,name):
 shutil.copy2(p,A/name);copies.append(dict(source=str(p),retained=name,sha256=sha(p)))
for name in ['saved-manifest.json','source-manifest.json','author-proof.json','native-fidelity-review.json','performance.json','package-reverified.json','island-cook-verification.json','launcher-selection.json','atlas-manifest.json','native-contacts.json','survey-manifest.json']:
 copy(H/name,name)
for name in ['metrics.json','startup-contract.json','result.json']:copy(run/name,'packaged-'+name)
for v in read(run/'review-plan.json')['views']:copy(run/(v['name']+'.png'),'packaged-'+v['name']+'.png')
for label in ['baseline','candidate']:
 for name,view in [('camp','camp_arrival'),('shore','shore_detail'),('overhead','lagoon_overhead')]:copy(B/'art-native'/('aaa11-beach2-'+label+'-'+name+'-1')/(view+'.png'),label+'-'+name+'.png')
copy(B/'art-native/aaa11-beach2-reopened-camp-1/camp_arrival.png','reopened-camp.png');copy(H/'shore-sections.png','shore-sections.png')
files={}
def include(p,name):
 assert name not in files;files[name]=p
for folder in sorted((B/'art-native').glob('aaa11-beach2-*')):
 for p in folder.rglob('*'):
  if p.is_file():include(p,'native/'+p.relative_to(B/'art-native').as_posix())
for name in ['aaa11-beach2-native-exit-1','aaa11-beach2-reopened-exit-1']:
 for p in (B/'native'/name).rglob('*'):
  if p.is_file():include(p,'native-close/'+p.relative_to(B/'native').as_posix())
for name in ['aaa11-beach-profile-source-1','aaa11-beach-profile-native-1','aaa11-beach-profile-reopen-1','aaa11-beach-profile-package-1']:
 for p in (R/'gates/mcp'/name).rglob('*'):
  if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc' and p.name not in ('checkpoint-head-verified.json','commit-scope.json'):include(p,'controls/'+name+'/'+p.relative_to(R/'gates/mcp'/name).as_posix())
for p in (R/'unreal/SeaplaneVR/Saved/Profiling/CSV').glob('aaa11-beach2-perf-*.csv'):include(p,'editor-csv/'+p.name)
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
  with z.open(row['path']) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==row['sha256'],row['path']
for row in copies:assert sha(A/row['retained'])==row['sha256']
proof=dict(result='ALL_RETAINED_EVIDENCE_BYTES_VERIFIED',archive=target.name,sha256=sha(target),bytes=target.stat().st_size,entries=rows,copies=copies)
(A/'evidence-manifest.json').write_text(json.dumps(proof,indent=2)+'\n');print(json.dumps(dict(result=proof['result'],entries=len(rows),bytes=proof['bytes'],copied_files=len(copies))))
