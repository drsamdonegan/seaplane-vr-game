from pathlib import Path
import json,hashlib,shutil
H=Path(__file__).parent;old=H.with_name('cliff-light-even-v001');R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
rows=read(old/'unrelated-before.json')
for row in rows:
 p=R/row['path'];assert sha(p)==row['sha256'],row['path']
 if p.suffix=='.log':
  q=H/'preserved'/row['path'];q.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,q);assert sha(q)==row['sha256']
(H/'unrelated-before.json').write_text(json.dumps(rows,indent=2)+'\n')
for name in ('build-owned.ps1','capture-runtime.ps1','capture-motion.ps1','reverify-package.py','summarize-runtime.py','check-combat-startup.py','verify-runtime-startup.py','verify-motion.py','encode-motion.py','restore-build-logs.ps1'):
 text=(old/name).read_text().replace('home-island-refresh-2','new-island-sky-seam-1').replace('runtime-home-refresh-review-1','runtime-aaa182-sky-review-1').replace('runtime-aaa181-even-motion-1','runtime-aaa182-sky-motion-1').replace('cliff-light-even-v001','sky-streak-v001').replace('aaa181','aaa182').replace('softer-cliff-light.mp4','sky-seam-fixed.mp4')
 (H/name).write_text(text)
