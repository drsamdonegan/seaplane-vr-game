"""Select the integrated archive only after package, visuals, startup and preservation pass."""
from pathlib import Path
import json,hashlib
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert not (H/'launcher-selection.json').exists()
assert read(H/'package-reverified.json')['result']=='CURRENT_ARCHIVE_SOURCE_COOK_REVERIFIED'
assert read(H/'island-cook-verification.json')['result']=='INTEGRATED_COOK_DEPENDENCIES_PASS'
assert read(H/'preservation.json')['result']=='INTEGRATED_PRESERVATION_PASS'
run=R/'gates/journey-package/runtime-integrated-review-2';motion=run.with_name('runtime-integrated-motion-2')
for file,result in [('result.json','PACKAGED_CAMERA_CAPTURE_PASS'),('startup-contract.json','PASS'),('combat-startup.json','ART_PACKAGE_COMBAT_STARTUP_PASS'),('metrics.json','PACKAGED_FIXED_CAMERA_METRICS_VERIFIED'),('visual-review.json','PACKAGED_INTEGRATED_VISUALLY_REVIEWED')]:assert read(run/file)['result']==result
assert read(motion/'motion-metrics.json')['result']=='PACKAGED_CAMERA_MOTION_VERIFIED'
assert read(motion/'visual-review.json')['result']=='PACKAGED_MOTION_SAMPLES_REVIEWED'
target='D:/SeaplaneVR-Builds/new-island-integrated-2/archive/Windows';previous='D:/SeaplaneVR-Builds/new-island-canopy-1/archive/Windows'
assert Path(previous).is_dir() and (Path(target)/'SeaplaneVR/Binaries/Win64/SeaplaneVR.exe').is_file()
rows=[]
for old in read(H/'baseline.json')['selectors']:
 p=Path(old['config']);assert sha(p)==old['after_sha256'];assert read(p)['packaged_build']==previous
 rows.append(dict(config=str(p),before_text=p.read_text(encoding='utf-8-sig'),before_sha256=sha(p),previous_package=previous,selected_package=target))
assert len(rows)==2
for row in rows:
 p=Path(row['config']);value=read(p);value['packaged_build']=target;p.write_text(json.dumps(value,indent=2)+'\n',encoding='utf-8');assert read(p)==value;row.update(after_sha256=sha(p),all_other_settings_exact=True)
r=dict(result='CURRENT_INTEGRATED_BUILD_SELECTED',selectors=rows,prior_archive_preserved=True,scope='Latest coherent607actor scene: fractured shelf03, ColumnShelf03water,12beach talus and39leaf coverage bindings with the retained18.5m rickety jetty. Desktop diagnostic review passed; actual arrival/taxi, reference refinements and stereo performance remain open.',whole_goal_accepted=False)
(H/'launcher-selection.json').write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8');print(target)
