"""Hash finite closed native/runtime evidence; retain inspected image copies."""
from pathlib import Path
import json,hashlib,shutil
H=Path(__file__).parent;R=H.parents[3];A=R/'docs/audits/new-island/2026-09-22-horizon-water'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
files=[]
for directory in Path('D:/SeaplaneVR-Authoring/new-island/art-native').glob('aaa115-*'):
 for p in directory.rglob('*'):
  if p.is_file():files.append(dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)))
run=R/'gates/journey-package/runtime-horizon-water-review-1'
assert json.loads((run/'result.json').read_text(encoding='utf-8-sig'))['result']=='PACKAGED_CAMERA_CAPTURE_PASS'
for p in run.rglob('*'):
 if p.is_file() and p.suffix in ('.json','.csv','.log','.txt','.png'):files.append(dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)))
images=json.loads((A/'images.json').read_text())
assert not any(x['kind']=='packaged view actual pixels inspected' for x in images)
for name in ('offshore','taxi','shore','home_water'):
 p=run/(name+'.png');dest=A/('packaged-'+name+'.png');shutil.copyfile(p,dest);images.append(dict(path=str(dest.relative_to(R)),source=str(p),sha256=sha(p),kind='packaged view actual pixels inspected'))
(A/'images.json').write_text(json.dumps(images,indent=2)+'\n')
(H/'raw-evidence.json').write_text(json.dumps(dict(files=files,scope='Finite native diagnostics and material comparison, sampled motion, cost, fresh asset and save/reload receipts; current packaged stationary camera run. Full motion frames retained, only specified samples visually inspected.'),indent=2)+'\n')
print(json.dumps(dict(raw_files=len(files),inspected_image_copies=len(images))))
