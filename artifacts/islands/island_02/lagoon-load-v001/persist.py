"""Retain verified delivery evidence and exact resume queue after all owners exit."""
from pathlib import Path
import json,hashlib,shutil
H=Path(__file__).parent;R=H.parents[3];A=R/'docs/audits/new-island/2026-09-21-lagoon-load';B=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n',encoding='utf-8')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
for name,result in [('ownership-released.json','ALL_AUTHORING_OWNERS_RELEASED'),('preservation.json','INTEGRATED_PRESERVATION_PASS'),('launcher-selection.json','CURRENT_INTEGRATED_BUILD_SELECTED')]:assert read(H/name)['result']==result
note=(H/'final-note.md').read_text(encoding='utf-8');A.mkdir(parents=True,exist_ok=True)
(H/'RESUME.md').write_text(note,encoding='utf-8');(A/'README.md').write_text('# Calmer lagoon surface delivery\n\n'+note,encoding='utf-8')
p=R/'docs/goals/GAME-STATE.md';s=p.read_text(encoding='utf-8');start=s.index('Updated 2026-09-21. **NI-AAA priority:');end=s.index('**AAA93 ',start);p.write_text(s[:start]+'Updated 2026-09-21. **NI-AAA priority: AAA94 calmer lagoon water delivered.**\n\n'+note+'\n'+s[end:],encoding='utf-8')
p=R/'docs/goals/NEW-ISLAND-PROMPT.md';s=p.read_text(encoding='utf-8');start=s.index('**AAA93 ');p.write_text(s[:start]+note+'\n'+s[start:],encoding='utf-8')
viewed=[]
def retain(src,label):
 dest=A/(label+'.png');shutil.copyfile(src,dest);viewed.append(dict(path=dest.relative_to(R).as_posix(),sha256=sha(dest),actually_inspected=True))
for run in ['aaa94-before-finish-1','aaa94-after-finish-1','aaa94-fresh-ready-waterline-1','aaa94-fresh-production-waterline-1']:retain(B/run/'waterline.png',run)
for n in (0,10,17,25):retain(B/'aaa94-entrance-motion-1'/('native-%03d.png'%n),'native-entrance-%03d'%n)
static=R/'gates/journey-package/runtime-lagoon-surface-review-1';motion=static.with_name('runtime-lagoon-surface-motion-1')
for run in (static,motion):
 for name in read(run/'visual-review.json')['inspected_images']:retain(run/name,run.name+'-'+Path(name).stem)
 for name in ('visual-review.json','result.json','metrics.json','motion-metrics.json','startup-contract.json','combat-startup.json'):
  if (run/name).exists():shutil.copyfile(run/name,A/(run.name+'-'+name))
write(A/'viewed-images.json',viewed)
for name in ('production-manifest.json','visual-review.json','preservation.json','ownership-released.json','launcher-selection.json','package-reverified.json','island-cook-verification.json','fresh-production.json'):shutil.copyfile(H/name,A/name)
raw=[]
folders=list(B.glob('aaa94-*'))+list((R/'gates/mcp').glob('aaa94-lagoon-*'))+[static,motion]
for folder in folders:
 for p in sorted(folder.rglob('*')):
  if p.is_file():raw.append(dict(path=str(p),size=p.stat().st_size,sha256=sha(p)))
write(H/'raw-evidence-manifest.json',raw)
p=R/'.gitattributes';s=p.read_text(encoding='utf-8')
for pat in ('artifacts/islands/island_02/lagoon-load-v001/*.rollback','artifacts/islands/island_02/lagoon-load-v001/*.gz','docs/audits/new-island/2026-09-21-lagoon-load/*.png'):
 line=pat+' filter=lfs diff=lfs merge=lfs -text'
 if line not in s:s+='\n'+line+'\n'
p.write_text(s,encoding='utf-8');print(json.dumps(dict(retained_images=len(viewed),raw_files=len(raw))))
