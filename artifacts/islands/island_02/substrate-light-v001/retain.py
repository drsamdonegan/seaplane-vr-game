"""Retain the exact inspected images, native trial packages and raw receipts."""
from pathlib import Path
import json,hashlib,shutil
H=Path(__file__).parent;R=H.parents[3];B=Path('D:/SeaplaneVR-Authoring/new-island/art-native');A=R/'docs/audits/new-island/2026-09-21-substrate-light'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,d):p.write_text(json.dumps(d,indent=2)+'\n')
raw=[];viewed=[]
for folder in sorted(B.glob('aaa88-*')):
 for p in sorted(folder.rglob('*')):
  if p.is_file():raw.append(dict(path=str(p),size=p.stat().st_size,sha256=sha(p)))
for run,name in [('aaa88-entrance-'+label+'-1','entrance') for label in ('original','wet','half','scatter','bed-rock')]+[('aaa88-beach-original-1','beach'),('aaa88-jetty-original-1','jetty'),('aaa88-camp-original-1','camp_close')]:
 p=B/run/(name+'.png');q=A/(run+'-'+name+'.png');shutil.copyfile(p,q);viewed.append(dict(path=q.relative_to(R).as_posix(),sha256=sha(q),inspected=True))
write(H/'raw-evidence-manifest.json',raw);write(A/'viewed-images.json',viewed);shutil.copyfile(B/'aaa88-close-1/result.json',A/'restore-close.json')
native=R/'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/SubstrateLight_V1Trial';packages=[dict(path=p.relative_to(R).as_posix(),size=p.stat().st_size,sha256=sha(p)) for p in sorted(native.glob('*.uasset'))];assert len(packages)==6
write(H/'native-packages.json',dict(result='SAVED_UNASSIGNED_TRIAL_PACKAGES',packages=packages));print(json.dumps(dict(images=len(viewed),raw_files=len(raw),packages=len(packages))))
