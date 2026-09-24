"""Preserve inspected native/runtime frames and pin the full raw evidence."""
from pathlib import Path
import json,hashlib,shutil
H=Path(__file__).parent;R=H.parents[3];B=Path('D:/SeaplaneVR-Authoring/new-island/art-native');A=R/'docs/audits/new-island/2026-09-21-camp-review'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,d):p.write_text(json.dumps(d,indent=2)+'\n')
raw=[]
folders=list(sorted(B.glob('aaa90-*')))+[R/'gates/mcp/aaa90-camp-review-1',R/'gates/mcp/aaa90-camp-package-1']
for folder in folders:
 for p in sorted(folder.rglob('*')):
  if p.is_file():raw.append(dict(path=str(p),size=p.stat().st_size,sha256=sha(p)))
viewed=[]
def retain(p,name):
 q=A/name;shutil.copyfile(p,q);viewed.append(dict(path=q.relative_to(R).as_posix(),sha256=sha(q),inspected=True))
for run in ('aaa90-cloth-fresh-1','aaa90-cloth-production-1'):retain(B/run/'cloth_detail.png',run+'.png')
for run,last in [('aaa90-motion-approach-1','041'),('aaa90-motion-orbit-1','026'),('aaa90-motion-orbit-2','041'),('aaa90-motion-orbit-3','042')]:
 for n in ('000','013' if 'orbit-1' in run else '020',last):retain(B/run/('native-'+n+'.png'),run+'-'+n+'.png')
for run in ('runtime-camp-geometry-review-1','runtime-camp-geometry-motion-1'):
 folder=R/'gates/journey-package'/run
 for p in sorted(folder.rglob('*')):
  if p.is_file():raw.append(dict(path=str(p),size=p.stat().st_size,sha256=sha(p)))
 for name in (('cloth_detail','bedroll_detail','jetty') if 'review' in run else ('approach-000','approach-090','approach-179','orbit-000','orbit-090','orbit-179')):retain(folder/(name+'.png'),run+'-'+name+'.png')
 for name in ('result.json','visual-review.json','metrics.json','startup-contract.json','combat-startup.json','motion-metrics.json'):
  if (folder/name).exists():shutil.copyfile(folder/name,A/(run+'-'+name))
write(H/'raw-evidence-manifest.json',raw);write(A/'viewed-images.json',viewed)
for name in ('production-manifest.json','fresh-production.json','timing-summary.json','motion-review.json','launcher-selection.json','ownership-released.json'):shutil.copyfile(H/name,A/name)
print(json.dumps(dict(raw_files=len(raw),inspected_images=len(viewed))))
