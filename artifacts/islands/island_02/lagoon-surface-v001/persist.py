"""Persist the retained surface study and exact resumption point; no production promotion."""
from pathlib import Path
import json,hashlib,shutil
H=Path(__file__).parent;R=H.parents[3];A=R/'docs/audits/new-island/2026-09-21-lagoon-surface';B=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n',encoding='utf-8')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert read(H/'ownership-released.json')['result']=='ALL_AUTHORING_OWNERS_RELEASED'
assert read(H/'asset-verification-11688.json')['result']=='LAGOON_SURFACE_ASSETS_VERIFIED'
assert read(H/'preservation.json')['result']=='INTEGRATED_PRESERVATION_PASS'
assert read(B/'aaa93-close-fresh-4/result.json')['result']=='LAGOON_SURFACE_RESTORED_CLOSED'
assert read(H/'aaa93-candidate-motion-2-complete.json')['frames']==43
assert read(H/'aaa93-original-motion-1-complete.json')['frames']==42
assert read(H/'candidate.json')['compile_errors']==[]
note=(H/'final-note.md').read_text(encoding='utf-8')
A.mkdir(parents=True,exist_ok=True)
(H/'RESUME.md').write_text(note,encoding='utf-8');(A/'README.md').write_text('# Sheltered lagoon surface study\n\n'+note,encoding='utf-8')
p=R/'docs/goals/GAME-STATE.md';s=p.read_text(encoding='utf-8');start=s.index('Updated 2026-09-21. **NI-AAA priority:');end=s.index('**AAA92 ',start)
p.write_text(s[:start]+'Updated 2026-09-21. **NI-AAA priority: AAA93 water study saved; fresh-render discrepancy needs diagnosis.**\n\n'+note+'\n'+s[end:],encoding='utf-8')
p=R/'docs/goals/NEW-ISLAND-PROMPT.md';s=p.read_text(encoding='utf-8');start=s.index('**AAA92 ');p.write_text(s[:start]+note+'\n'+s[start:],encoding='utf-8')
viewed=[]
def retain(run,name):
 src=B/run/(name+'.png');dest=A/(run+'-'+name+'.png');shutil.copyfile(src,dest);viewed.append(dict(path=dest.relative_to(R).as_posix(),sha256=sha(dest),actually_inspected=True))
for run,name in [('aaa93-original-waterline-1','waterline'),('aaa93-candidate-waterline-1','waterline'),('aaa93-original-shore-1','shore'),('aaa93-candidate-shore-1','shore'),('aaa93-original-home-1','home'),('aaa93-candidate-home-1','home'),('aaa93-candidate-aerial-1','aerial'),('aaa93-candidate-entrance-1','entrance'),('aaa93-fresh-waterline-1','waterline'),('aaa93-fresh2-original-waterline-1','waterline'),('aaa93-fresh2-waterline-1','waterline'),('aaa93-fresh2-recompiled-waterline-1','waterline'),('aaa93-fresh3-waterline-1','waterline'),('aaa93-fresh-instance-waterline-2','waterline'),('aaa93-fresh4-waterline-1','waterline')]:retain(run,name)
for run,nums in [('aaa93-candidate-motion-1',(0,19,38)),('aaa93-candidate-motion-2',(0,21,42)),('aaa93-original-motion-1',(0,21,41))]:
 for n in nums:retain(run,'native-%03d'%n)
write(A/'viewed-images.json',viewed)
review=dict(result='NOT_PROMOTABLE_FRESH_RENDER_FAILED',candidate='LagoonSurface01 parent with rejected MI01/MI02',positive=['Calmer hierarchy at waterline and jetty; broad ripples dominate the smallest highlights.','Reference6 direction supported; turquoise retained.','No material GPU increase resolved by narrow paired comparison.'],limitations=['NI-V93-WATER-LOAD-01: both saved instances render flat after restart; recompile/resave/recreate did not persist a fix.','Timing and moving evidence apply only to working in-session preview.','Reference lighting, beach/shallow composition and NI-V56-BED-01 remain.','Only three frames per corrected motion sequence inspected; no full temporal/VR or played acceptance.','First camera move rejected because it lost water from view.','Home material/actor proof exact; stills include differing streamed detail.'],production_promoted=False,whole_goal_accepted=False)
write(H/'visual-review.json',review)
for name in ('candidate.json','visual-review.json','performance-summary.json','asset-verification-11688.json','recompiled-save.json','preservation.json','ownership-released.json'):shutil.copyfile(H/name,A/name)
raw=[]
for folder in list(B.glob('aaa93-*'))+[R/'gates/mcp/aaa93-lagoon-surface-1']+list((R/'gates/mcp').glob('aaa93-lagoon-fresh-*')):
 for p in sorted(folder.rglob('*')):
  if p.is_file():raw.append(dict(path=str(p),size=p.stat().st_size,sha256=sha(p)))
write(H/'raw-evidence-manifest.json',raw)
p=R/'.gitattributes';s=p.read_text(encoding='utf-8')
for pat in ('artifacts/islands/island_02/lagoon-surface-v001/*.csv','artifacts/islands/island_02/lagoon-surface-v001/*.rollback','docs/audits/new-island/2026-09-21-lagoon-surface/*.png'):
 line=pat+' filter=lfs diff=lfs merge=lfs -text'
 if line not in s:s+='\n'+line+'\n'
p.write_text(s,encoding='utf-8');print(json.dumps(dict(retained_images=len(viewed),raw_files=len(raw))))
