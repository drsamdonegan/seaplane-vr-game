"""Select the new camp archive only after current package/render/startup evidence."""
from pathlib import Path
import json,hashlib
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert not (H/'launcher-selection.json').exists();assert read(H/'runtime-retention.json')['result']=='RETAIN_TARGETED_SHRUB_DELIVERY'
for file,result in [('package-reverified.json','CURRENT_ARCHIVE_SOURCE_COOK_REVERIFIED'),('island-cook-verification.json','INTEGRATED_COOK_DEPENDENCIES_PASS'),('preservation.json','INTEGRATED_PRESERVATION_PASS')]:assert read(H/file)['result']==result
run=R/'gates/journey-package/runtime-shrub-targeted-review-1';motion=run.with_name('runtime-shrub-targeted-motion-1')
for file,result in [('result.json','PACKAGED_CAMERA_CAPTURE_PASS'),('startup-contract.json','PASS'),('combat-startup.json','ART_PACKAGE_COMBAT_STARTUP_PASS'),('metrics.json','PACKAGED_FIXED_CAMERA_METRICS_VERIFIED'),('visual-review.json','PACKAGED_INTEGRATED_VISUALLY_REVIEWED')]:assert read(run/file)['result']==result
assert read(motion/'motion-metrics.json')['result']=='PACKAGED_CAMERA_MOTION_VERIFIED';assert read(motion/'visual-review.json')['result']=='PACKAGED_MOTION_SAMPLES_REVIEWED'
target='D:/SeaplaneVR-Builds/new-island-shrub-detail-4/archive/Windows';previous='D:/SeaplaneVR-Builds/new-island-cliffside-growth-1/archive/Windows';assert Path(previous).is_dir() and (Path(target)/'SeaplaneVR/Binaries/Win64/SeaplaneVR.exe').is_file();rows=[]
for old in read(H/'baseline.json')['selectors']:
 p=Path(old['config']);assert sha(p)==old['sha256'] and read(p)['packaged_build']==previous;rows.append(dict(config=str(p),before_text=p.read_text(encoding='utf-8-sig'),before_sha256=sha(p),previous_package=previous,selected_package=target))
assert len(rows)==2
for row in rows:
 p=Path(row['config']);value=read(p);value['packaged_build']=target;p.write_text(json.dumps(value,indent=2)+'\n',encoding='utf-8');assert read(p)==value;row.update(after_sha256=sha(p),all_other_settings_exact=True)
r=dict(result='CURRENT_INTEGRATED_BUILD_SELECTED',selectors=rows,prior_archive_preserved=True,scope='625actor world with finer intermediate foliage for420small understorey plants and23 smaller cliffside trees and corrected root contact,scanned beach stones, matching contact shadows,shoreline-aware reflected cliff caustics and sheltered water illumination,calmer lagoon surface,1757plants, accepted cliffs,15coastal rocks and18.5m jetty. Desktop diagnostic review only; played arrival, stereo and final AAA remain open.',whole_goal_accepted=False);(H/'launcher-selection.json').write_text(json.dumps(r,indent=2)+'\n');print(target)
