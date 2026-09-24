"""Select only after the fresh map and new archive have been verified and reviewed."""
from pathlib import Path
import json,hashlib
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert not (H/'launcher-selection.json').exists()
for file,result in [('package-reverified.json','CURRENT_ARCHIVE_SOURCE_COOK_REVERIFIED'),('island-cook-verification.json','INTEGRATED_COOK_DEPENDENCIES_PASS'),('preservation.json','INTEGRATED_PRESERVATION_PASS')]:assert read(H/file)['result']==result
run=R/'gates/journey-package/runtime-cliff-coverage-review-1'
for file,result in [('result.json','PACKAGED_CAMERA_CAPTURE_PASS'),('startup-contract.json','PASS'),('combat-startup.json','ART_PACKAGE_COMBAT_STARTUP_PASS'),('metrics.json','PACKAGED_FIXED_CAMERA_METRICS_VERIFIED'),('visual-review.json','PACKAGED_INTEGRATED_VISUALLY_REVIEWED')]:assert read(run/file)['result']==result
motion=read(H/'packaged-motion-verified.json');assert motion['per_frame_csv_sequence_exact'] and motion['native_exit_code_verified']
assert read(H/'fresh-verification.json')['promoted'] is True
assert read(H/'candidate-status.json')['result']=='COVERAGE_01_QUALIFIED_FOR_DELIVERY'
package_path=R/'gates/journey-package/build-new-island-cliff-coverage-1/package.json';package=read(package_path);target=package['archive'];assert (Path(target)/'SeaplaneVR/Binaries/Win64/SeaplaneVR.exe').is_file();rows=[]
for old in read(H/'baseline.json')['selectors']:
 p=Path(old['config']);assert sha(p)==old['after_sha256'];previous=read(p)['packaged_build'];assert previous==old['selected_package'] and Path(previous).is_dir();rows.append(dict(config=str(p),before_text=p.read_text(encoding='utf-8-sig'),before_sha256=sha(p),previous_package=previous,selected_package=target))
assert len(rows)==2
for row in rows:
 p=Path(row['config']);v=read(p);v['packaged_build']=target;p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8');assert read(p)==v;row.update(after_sha256=sha(p),all_other_settings_exact=True)
r=dict(result='CURRENT_INTEGRATED_BUILD_SELECTED',selectors=rows,prior_archive_preserved=True,scope='Qualified Coverage01 reflected cliff light delivered. Full625world save/reopen and fresh proof; new package and diagnostic views checked. Qualification includes consecutive native motion and comparative cliff shader cost; geometry and collision unchanged. Played arrival, stereo and final user visual acceptance remain open.',whole_goal_accepted=False)
(H/'launcher-selection.json').write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8');saved=read(H/'production-manifest.json');saved.update(package_pending=False,package=str(package_path),package_sha256=sha(package_path));(H/'production-manifest.json').write_text(json.dumps(saved,indent=2)+'\n',encoding='utf-8');print(target)
