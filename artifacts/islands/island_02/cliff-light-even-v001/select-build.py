"""Switch both existing launchers after native packaged review, preserving previous archive."""
from pathlib import Path
import json,hashlib
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert not (H/'launcher-selection.json').exists()
for name,expected in [('world-change-verification.json','SAVED_WORLD_APPEARANCE_ONLY_PASS'),('island-cook-verification.json','INTEGRATED_COOK_DEPENDENCIES_PASS'),('package-reverified.json','FINAL_ARCHIVE_AND_AFFECTED_SOURCE_VERIFIED')]:assert read(H/name)['result']==expected
run=R/'gates/journey-package/runtime-home-refresh-review-1'
for name,expected in [('result.json','PACKAGED_CAMERA_CAPTURE_PASS'),('metrics.json','PACKAGED_FIXED_CAMERA_METRICS_VERIFIED'),('startup-contract.json','PASS'),('combat-startup.json','ART_PACKAGE_COMBAT_STARTUP_PASS'),('visual-review.json','PACKAGED_INTEGRATED_VISUALLY_REVIEWED')]:assert read(run/name)['result']==expected
motion=read(H/'packaged-motion-verified.json');assert motion['per_frame_csv_sequence_exact'] and motion['native_exit_code_verified']
assert read(H/'motion-visual-review.json')['reviewed']
package_path=R/'gates/journey-package/build-home-island-refresh-2/package.json';package=read(package_path);assert package['result']=='PASS'
previous=read(H.with_name('cliff-light-delivery-v001')/'launcher-selection.json');rows=[]
for old in previous['selectors']:
 p=Path(old['config']);assert sha(p)==old['after_sha256'];config=read(p);assert config['packaged_build']==old['selected_package'];assert Path(config['packaged_build']).is_dir()
 rows.append(dict(config=str(p),before_text=p.read_text(encoding='utf-8-sig'),before_sha256=sha(p),previous_package=config['packaged_build'],selected_package=package['archive']))
assert len(rows)==2
for row in rows:
 p=Path(row['config']);config=read(p);config['packaged_build']=package['archive'];p.write_text(json.dumps(config,indent=2)+'\n');assert read(p)==config;row['after_sha256']=sha(p)
receipt=dict(result='CURRENT_INTEGRATED_BUILD_SELECTED',package_sha256=sha(package_path),selectors=rows,scope='Softer broader reflected cliff light and original island visual refresh. Native packaged views/motion and startup checked. Previous archive preserved. User visual acceptance, played route and headset pacing remain open.')
(H/'launcher-selection.json').write_text(json.dumps(receipt,indent=2)+'\n');print(package['archive'])
