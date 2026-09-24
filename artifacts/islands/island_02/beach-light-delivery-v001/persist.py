from pathlib import Path
import json,hashlib,shutil
H=Path(__file__).parent;R=H.parents[3];A=R/'docs/audits/new-island/2026-09-22-beach-light-delivery';B=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n',encoding='utf-8')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
for name,result in [('ownership-released.json','ALL_AUTHORING_OWNERS_RELEASED'),('preservation.json','INTEGRATED_PRESERVATION_PASS'),('launcher-selection.json','CURRENT_INTEGRATED_BUILD_SELECTED')]:assert read(H/name)['result']==result
note=(H/'final-note.md').read_text(encoding='utf-8');A.mkdir(parents=True,exist_ok=True)
(H/'RESUME.md').write_text(note,encoding='utf-8');(A/'README.md').write_text('# Shoreline-aware cliff light delivery\n\n'+note,encoding='utf-8')
p=R/'docs/goals/GAME-STATE.md';s=p.read_text(encoding='utf-8');start=s.index('Updated 2026-09-22. **NI-AAA priority:');end=s.index('**AAA98 —',start);p.write_text(s[:start]+'Updated 2026-09-22. **NI-AAA priority: AAA99 shoreline-aware cliff light delivered.**\n\n'+note+'\n'+s[end:],encoding='utf-8')
p=R/'docs/goals/NEW-ISLAND-PROMPT.md';s=p.read_text(encoding='utf-8');start=s.index('**AAA99 LIVE');end=s.index('**AAA98 —',start);p.write_text(s[:start]+note+'\n'+s[end:],encoding='utf-8')
viewed=[]
def retain(src,label):
 dest=A/(label+'.png');shutil.copyfile(src,dest);viewed.append(dict(path=dest.relative_to(R).as_posix(),sha256=sha(dest),actually_inspected=True))
retain(B/'aaa99-fresh-shore-1/shore.png','fresh-saved-shore')
static=R/'gates/journey-package/runtime-beach-light-review-1';motion=static.with_name('runtime-beach-light-motion-1')
for run in (static,motion):
 for name in read(run/'visual-review.json')['inspected_images']:retain(run/name,run.name+'-'+Path(name).stem)
 for name in ('visual-review.json','result.json','metrics.json','motion-metrics.json','startup-contract.json','combat-startup.json'):
  if (run/name).exists():shutil.copyfile(run/name,A/(run.name+'-'+name))
write(A/'viewed-images.json',viewed)
for name in ('production-manifest.json','visual-review.json','preservation.json','ownership-released.json','launcher-selection.json','package-reverified.json','island-cook-verification.json','fresh-production.json','performance-summary.json'):shutil.copyfile(H/name,A/name)
raw=[]
for folder in list(B.glob('aaa99-*'))+list((R/'gates/mcp').glob('aaa99-*'))+[static,motion]:
 for p in sorted(folder.rglob('*')):
  if p.is_file():raw.append(dict(path=str(p),size=p.stat().st_size,sha256=sha(p)))
write(H/'raw-evidence-manifest.json',raw)
p=R/'.gitattributes';s=p.read_text(encoding='utf-8')
for pat in ('artifacts/islands/island_02/beach-light-delivery-v001/*.rollback','artifacts/islands/island_02/beach-light-delivery-v001/*.gz','artifacts/islands/island_02/beach-light-delivery-v001/*.csv','docs/audits/new-island/2026-09-22-beach-light-delivery/*.png'):
 line=pat+' filter=lfs diff=lfs merge=lfs -text'
 if line not in s:s+='\n'+line+'\n'
p.write_text(s,encoding='utf-8');print(json.dumps(dict(retained_images=len(viewed),raw_files=len(raw))))
