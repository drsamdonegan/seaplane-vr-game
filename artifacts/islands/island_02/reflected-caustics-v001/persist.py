from pathlib import Path
import json,hashlib,shutil
H=Path(__file__).parent;R=H.parents[3];A=R/'docs/audits/new-island/2026-09-21-reflected-caustics';B=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n',encoding='utf-8')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
for name,result in [('ownership-released.json','ALL_AUTHORING_OWNERS_RELEASED'),('preservation.json','INTEGRATED_PRESERVATION_PASS'),('launcher-selection.json','CURRENT_INTEGRATED_BUILD_SELECTED')]:assert read(H/name)['result']==result
note=(H/'final-note.md').read_text(encoding='utf-8');A.mkdir(parents=True,exist_ok=True)
(H/'RESUME.md').write_text(note,encoding='utf-8');(A/'README.md').write_text('# Flowing water light on the lagoon cliffs\n\n'+note,encoding='utf-8')
p=R/'docs/goals/GAME-STATE.md';s=p.read_text(encoding='utf-8');start=s.index('Updated 2026-09-21. **NI-AAA priority:');end=s.index('**AAA94 —',start);p.write_text(s[:start]+'Updated 2026-09-21. **NI-AAA priority: AAA95 reflected cliff caustics delivered.**\n\n'+note+'\n'+s[end:],encoding='utf-8')
p=R/'docs/goals/NEW-ISLAND-PROMPT.md';s=p.read_text(encoding='utf-8');start=s.index('**AAA95 LIVE');end=s.index('**AAA94 —',start);p.write_text(s[:start]+note+'\n'+s[end:],encoding='utf-8')
viewed=[]
def retain(src,label):
 dest=A/(label+'.png');shutil.copyfile(src,dest);viewed.append(dict(path=dest.relative_to(R).as_posix(),sha256=sha(dest),actually_inspected=True))
for run,name in [('aaa95-original-wall-1','wall_close'),('aaa95-candidate-wall-1','wall_close'),('aaa95-candidate-wall-2','wall_close'),('aaa95-candidate-waterline-2','waterline'),('aaa95-candidate-right-2','wall_right'),('aaa95-candidate-right-context-2','wall_right'),('aaa95-fresh-wall-2','wall_close')]:retain(B/run/(name+'.png'),run+'-'+name)
for n in (0,20,40):retain(B/'aaa95-wall-motion-2'/('native-%03d.png'%n),'native-wall-%03d'%n)
static=R/'gates/journey-package/runtime-reflected-caustics-review-1';motion=static.with_name('runtime-reflected-caustics-motion-1')
for run in (static,motion):
 for name in read(run/'visual-review.json')['inspected_images']:retain(run/name,run.name+'-'+Path(name).stem)
 for name in ('visual-review.json','result.json','metrics.json','motion-metrics.json','startup-contract.json','combat-startup.json'):
  if (run/name).exists():shutil.copyfile(run/name,A/(run.name+'-'+name))
write(A/'viewed-images.json',viewed)
for name in ('production-manifest.json','visual-review.json','preservation.json','ownership-released.json','launcher-selection.json','package-reverified.json','island-cook-verification.json','fresh-production.json','performance-summary.json'):shutil.copyfile(H/name,A/name)
raw=[]
for folder in list(B.glob('aaa95-*'))+list((R/'gates/mcp').glob('aaa95-*'))+[static,motion]:
 for p in sorted(folder.rglob('*')):
  if p.is_file():raw.append(dict(path=str(p),size=p.stat().st_size,sha256=sha(p)))
write(H/'raw-evidence-manifest.json',raw)
p=R/'.gitattributes';s=p.read_text(encoding='utf-8')
for pat in ('artifacts/islands/island_02/reflected-caustics-v001/*.rollback','artifacts/islands/island_02/reflected-caustics-v001/*.gz','artifacts/islands/island_02/reflected-caustics-v001/*.csv','docs/audits/new-island/2026-09-21-reflected-caustics/*.png'):
 line=pat+' filter=lfs diff=lfs merge=lfs -text'
 if line not in s:s+='\n'+line+'\n'
p.write_text(s,encoding='utf-8');print(json.dumps(dict(retained_images=len(viewed),raw_files=len(raw))))
