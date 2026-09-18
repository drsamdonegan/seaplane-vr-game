"""Select the verified current island archive in the two existing local PSVR2 launchers."""
from pathlib import Path
import json,hashlib
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
assert read(H/'reflection-package-reverified.json')['result']=='CURRENT_ARCHIVE_SOURCE_COOK_REVERIFIED'
assert read(R/'gates/journey-package/runtime-cove-reflection-review-1/result.json')['result']=='PACKAGED_CAMERA_CAPTURE_PASS'
assert read(R/'gates/journey-package/runtime-cove-reflection-review-1/startup-contract.json')['result']=='PASS'
target='D:/SeaplaneVR-Builds/new-island-cove-reflections-1/archive/Windows'
previous='D:/SeaplaneVR-Builds/new-island-cove-integrated-1/archive/Windows'
assert Path(previous).is_dir() and (Path(target)/'SeaplaneVR/Binaries/Win64/SeaplaneVR.exe').is_file()
paths=[R/'tools/psvr2/.local/machine.json',Path('C:/Users/User/Desktop/seaplane-vr-playtest/tools/psvr2/.local/machine.json')]
rows=[]
for path in paths:
 before=path.read_bytes();old=read(path);assert old['packaged_build']==previous
 rows.append(dict(config=str(path),before_text=before.decode('utf-8-sig'),before_sha256=hashlib.sha256(before).hexdigest(),previous_package=previous,selected_package=target))
receipt=H/'launcher-reflection-selection.json';assert not receipt.exists()
for row,path in zip(rows,paths):
 old=read(path);after=dict(old,packaged_build=target);path.write_text(json.dumps(after,indent=2)+'\n');assert read(path)==after
 row.update(all_other_settings_exact=True,after_sha256=hashlib.sha256(path.read_bytes()).hexdigest())
receipt.write_text(json.dumps(dict(result='CURRENT_REVIEW_BUILD_SELECTED',selectors=rows,prior_archive_preserved=True,scope='Current art review build. Reflection data repaired; optimization and final flight/taxi/headset/user review remain; not final AAA acceptance.'),indent=2));print(target)
