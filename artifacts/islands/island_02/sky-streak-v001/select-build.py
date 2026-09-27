"""Select the verified seam fix in both existing launchers, with exact rollback."""
from pathlib import Path
import json,hashlib
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert not (H/'launcher-selection.json').exists()
for name,result in [('world-change-verification.json','SAVED_WORLD_SKY_ONLY_PASS'),('island-cook-verification.json','INTEGRATED_COOK_DEPENDENCIES_PASS'),('package-reverified.json','FINAL_ARCHIVE_AND_AFFECTED_SOURCE_VERIFIED')]:assert read(H/name)['result']==result
run=R/'gates/journey-package/runtime-aaa182-sky-review-1'
for name,result in [('result.json','PACKAGED_CAMERA_CAPTURE_PASS'),('metrics.json','PACKAGED_FIXED_CAMERA_METRICS_VERIFIED'),('startup-contract.json','PASS'),('combat-startup.json','ART_PACKAGE_COMBAT_STARTUP_PASS'),('visual-review.json','PACKAGED_SKY_VISUALLY_REVIEWED')]:assert read(run/name)['result']==result
motion=read(H/'packaged-motion-verified.json');assert motion['per_frame_csv_sequence_exact'] and motion['native_exit_code_verified']
assert read(H/'motion-visual-review.json')['reviewed']
p=R/'gates/journey-package/build-new-island-sky-seam-1/package.json';package=read(p);assert package['result']=='PASS'
previous=read(H.with_name('cliff-light-even-v001')/'launcher-selection.json');rows=[]
for old in previous['selectors']:
 c=Path(old['config']);assert sha(c)==old['after_sha256'];config=read(c);assert config['packaged_build']==old['selected_package'];assert Path(config['packaged_build']).is_dir()
 rows.append(dict(config=str(c),before_text=c.read_text(encoding='utf-8-sig'),before_sha256=sha(c),previous_package=config['packaged_build'],selected_package=package['archive']))
assert len(rows)==2
for row in rows:
 c=Path(row['config']);config=read(c);config['packaged_build']=package['archive'];c.write_text(json.dumps(config,indent=2)+'\n');assert read(c)==config;row['after_sha256']=sha(c)
(H/'launcher-selection.json').write_text(json.dumps(dict(result='CURRENT_INTEGRATED_BUILD_SELECTED',package_sha256=sha(p),selectors=rows,scope='Sky seam correction on top of the softer cliff-light and home refresh. Previous archive preserved. Full AAA, played route and headset acceptance remain open.'),indent=2)+'\n')
print(package['archive'])
