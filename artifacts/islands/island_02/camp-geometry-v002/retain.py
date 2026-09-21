"""Pin inspected frames, saved native packages and raw serial evidence."""
from pathlib import Path
import json,hashlib,shutil
H=Path(__file__).parent;R=H.parents[3];B=Path('D:/SeaplaneVR-Authoring/new-island/art-native');A=R/'docs/audits/new-island/2026-09-21-camp-geometry'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n')
raw=[]
for folder in sorted(B.glob('aaa89-*'))+[R/'gates/mcp/aaa89-camp-source-1',R/'gates/mcp/aaa89-camp-native-1']:
 for p in sorted(folder.rglob('*')):
  if p.is_file():raw.append(dict(path=str(p),size=p.stat().st_size,sha256=sha(p)))
views=[('aaa89-camp-original-1','camp_close'),('aaa89-camp-candidate-1','camp_close'),('aaa89-cloth-candidate-1','cloth_detail'),('aaa89-cloth-candidate-3','cloth_detail'),('aaa89-bedroll-candidate-3','bedroll_detail'),('aaa89-camp-candidate-3','camp_close'),('aaa89-jetty-candidate-3','jetty'),('aaa89-bedroll-candidate-4','bedroll_detail'),('aaa89-cloth-candidate-4','cloth_detail'),('aaa89-cloth-original-2','cloth_detail')]
viewed=[]
for run,name in views:
 p=B/run/(name+'.png');q=A/(run+'-'+name+'.png');shutil.copyfile(p,q);viewed.append(dict(path=q.relative_to(R).as_posix(),sha256=sha(q),inspected=True))
write(A/'viewed-images.json',viewed);write(H/'raw-evidence-manifest.json',raw)
shutil.copyfile(B/'aaa89-close-1/result.json',A/'restore-close.json');shutil.copyfile(H/'study-manifest.json',A/'study-manifest.json')
native=R/'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/CampGeometry_V2Trial';packages=[dict(path=p.relative_to(R).as_posix(),size=p.stat().st_size,sha256=sha(p)) for p in sorted(native.iterdir()) if p.suffix in ('.umap','.uasset')];assert len(packages)==13
write(H/'native-packages.json',dict(result='CAMP_STUDY_SAVED_UNPROMOTED',packages=packages));print(json.dumps(dict(images=len(viewed),raw=len(raw),packages=len(packages))))
