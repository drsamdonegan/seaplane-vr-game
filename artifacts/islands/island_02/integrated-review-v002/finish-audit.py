"""Archive integrated review evidence and verify the unchanged delivered world."""
from pathlib import Path
import json,hashlib,shutil,zipfile,subprocess
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
b=read(H/'baseline.json');s=b['saved']
for p,d in b['unrelated'].items():assert sha(R/p)==d,p
for row in b['external_files']:assert sha(R/row['path'])==row['sha256']
for row in b['selectors']:assert sha(Path(row['config']))==row['after_sha256']
for p,d in s['packages'].items():assert sha(R/p)==d,p
maps=R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps'
assert sha(maps/'L_IslandJourney_V1.umap')==s['map_sha256']
assert sha(maps/'L_IslandJourney_V1_BuiltData.uasset')==s['built_data_sha256']
package_path=Path(s['package']);assert sha(package_path)==s['package_sha256'];package=read(package_path)
for row in package['package_files']:assert sha(Path(row['path']))==row['sha256']
for row in read(H/'reused-current-views.json'):assert sha(Path(row['path']))==row['sha256']
run=R/'gates/journey-package/runtime-aaa162-integrated-stills-1'
metrics=read(run/'metrics.json');assert metrics['result']=='PACKAGED_FIXED_CAMERA_METRICS_VERIFIED'
shutil.copyfile(run/'metrics.json',H/'stills-metrics.json')
for p in run.glob('*.png'):shutil.copyfile(p,H/p.name)
shutil.copyfile(R/'gates/journey-package/runtime-aaa162-approach-motion-2/glide120.png',H/'lagoon-caustics.png')
raw=[p for p in run.rglob('*') if p.is_file()];archive=H/'stills-raw-evidence.zip';assert not archive.exists();manifest=[]
with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for p in raw:
  name=p.relative_to(run).as_posix();digest=sha(p);z.write(p,name,compress_type=zipfile.ZIP_STORED if p.suffix=='.png' else zipfile.ZIP_DEFLATED);assert sha(p)==digest;manifest.append(dict(path=name,sha256=digest,bytes=p.stat().st_size))
with zipfile.ZipFile(archive) as z:
 for row in manifest:
  with z.open(row['path']) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==row['sha256']
(H/'stills-archive.json').write_text(json.dumps(dict(path=archive.name,sha256=sha(archive),files=manifest),indent=2)+'\n')
allowed=set(b['unrelated'])|{'.gitattributes','docs/goals/GAME-STATE.md','docs/goals/NEW-ISLAND-PROMPT.md'}
changed=set(subprocess.check_output(['git','diff','--name-only'],cwd=R).decode().splitlines());assert changed<=allowed,changed-allowed
(H/'preservation.json').write_text(json.dumps(dict(result='PRODUCTION_AND_CURRENT_ARCHIVE_EXACT',map_sha256=s['map_sha256'],built_data_sha256=s['built_data_sha256'],selected_packages=len(s['packages']),unrelated=len(b['unrelated']),external=len(b['external_files']),selectors=len(b['selectors']),archive_payload_files=len(package['package_files']),package_sha256=s['package_sha256'],scope='No editor or authored mutations. Current production, unrelated files, selectors and all archive payload hashes match baseline. H160 remains canonical.',whole_goal_accepted=False),indent=2)+'\n')
print(json.dumps(dict(result='INTEGRATED_EVIDENCE_ARCHIVED_PRODUCTION_EXACT',stills_raw_files=len(raw))))
