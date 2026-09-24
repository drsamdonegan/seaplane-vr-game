"""Select only the fully verified current art review archive in both existing launchers."""
from pathlib import Path
import json,hashlib
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
assert read(H/'package-reverified.json')['result']=='CURRENT_ARCHIVE_SOURCE_COOK_REVERIFIED'
run=R/'gates/journey-package/runtime-leaf-shade-review-1';assert read(run/'result.json')['result']=='PACKAGED_CAMERA_CAPTURE_PASS';assert read(run/'startup-contract.json')['result']=='PASS';assert read(run/'metrics.json')['result']=='PACKAGED_FIXED_CAMERA_METRICS_VERIFIED'
target='D:/SeaplaneVR-Builds/new-island-leaf-shade-2/archive/Windows';previous='D:/SeaplaneVR-Builds/new-island-water-bake-1/archive/Windows'
assert Path(previous).is_dir() and (Path(target)/'SeaplaneVR/Binaries/Win64/SeaplaneVR.exe').is_file()
paths=[R/'tools/psvr2/.local/machine.json',Path('C:/Users/User/Desktop/seaplane-vr-playtest/tools/psvr2/.local/machine.json')];rows=[]
for p in paths:
 before=p.read_bytes();assert read(p)['packaged_build']==previous;rows.append(dict(config=str(p),before_text=before.decode('utf-8-sig'),before_sha256=hashlib.sha256(before).hexdigest(),previous_package=previous,selected_package=target))
receipt=H/'launcher-selection.json';assert not receipt.exists()
for row,p in zip(rows,paths):
 after=dict(read(p),packaged_build=target);p.write_text(json.dumps(after,indent=2)+'\n');assert read(p)==after;row.update(all_other_settings_exact=True,after_sha256=hashlib.sha256(p.read_bytes()).hexdigest())
receipt.write_text(json.dumps(dict(result='CURRENT_REVIEW_BUILD_SELECTED',selectors=rows,prior_archive_preserved=True,scope='Source-shaded canopy and refreshed lagoon reflection review build; normal flight/taxi, user visual review and stereo performance remain. NI-AAA active.'),indent=2)+'\n');print(target)
