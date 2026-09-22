"""Archive actual diagnostic pixels, evidence digests and scoped conclusions."""
from pathlib import Path
import json,hashlib,shutil
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n')
audit=R/'docs/audits/new-island/2026-09-22-startup-readiness';audit.mkdir(exist_ok=True)
selected={'runtime-startup-readiness-1':['home-8','home-65','match_roof-1','match_roof-8','match_roof-30','match_roof-120','match_roof-400','shore_float-1','shore_float-400'], 'runtime-readiness-approach-1':['offshore-90','offshore-115','offshore-120','taxi-30','taxi-50','match_roof-1','match_roof-400']}
evidence=[];owners=[]
for run,names in selected.items():
 base=R/'gates/journey-package'/run
 result=read(base/'result.json');assert result['result']=='PACKAGED_CAMERA_CAPTURE_PASS' and result['exit_code']==0
 assert read(base/'startup-contract.json')['result']=='PASS'
 owners.append(dict(run=run,pid=result['pid'],exit_code=0,ended_utc=result['ended_utc'],camera_calls=result['camera_calls']))
 for name in names:
  source=base/(name+'.png');dest=audit/(run+'-'+name+'.png');shutil.copyfile(source,dest);assert sha(source)==sha(dest)
 for p in sorted(base.rglob('*')):
  if p.is_file() and p.suffix.lower() in ('.json','.csv','.log','.txt','.png'):evidence.append(dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)))
write(H/'raw-evidence.json',dict(files=evidence,owners=owners))
review=dict(result='RETAIN_PRODUCTION_NO_STREAMING_CHANGE_JUSTIFIED',previous_turn='PROGRESS',whole_goal_accepted=False,inspected=selected,findings=[
 'Abrupt early teleport under the arch shows visibly soft near rock in first/+8 frames, improved by +30 and sharp at +120/+400. Global streaming backlog reaches zero with >=99.9 percent at 2.09937 seconds after pose start in this instrumented run; not a per-texture completion time.',
 'Subsequent shore_float first and settled images retain comparable beach/cliff detail. Moving water/caustics change naturally; image identity is not expected.',
 'Fresh-process 181-pose offshore-to-arch visibility proxy reaches final pose at CSV row5490 /94.81113 capture seconds. First and +400 captured arch views show comparable sharp detail. All630 final-pose CSV frames report global DesiredDataLoadedPercent100 and PendingStreamInData0.',
 'Black initial player frames are consistent with intentional flat-mode initial suspension/fade awaiting F resume; the offscreen run sends no player input. They are not evidence of missing environment textures.',
 'NI-V114-HORIZON-01: dark dotted horizontal band extends across water beside the island in offshore-90,115,120 and taxi-30. Cause unproven; independently inspect actual sea geometry/material/scene layers before changing assets.'
 ],scope='Current immutable entrance-light-1 package, monoscopic D3D11/SM5 1600x900. Two fresh processes, not cold OS/driver caches. Approach is half-second camera steps, not player input, flight/landing/taxi or a complete moving/stereo review. Screenshots and profiler perturb timings. PSO -1 means unavailable. No changed assets, C++, Blueprints, launch selectors or package.',next='Investigate NI-V114-HORIZON-01 using the recorded offshore/taxi poses, inspect authoritative sea and nearby layer bounds/materials first, then reversible native isolation. Preserve wave height/physical water, caustics, home sea, arch and routes. Do not repeat static streaming captures or alter global residency without new evidence.')
write(H/'visual-review.json',review)
(audit/'README.md').write_text('# Packaged startup and first-visibility review\n\nThe current entrance-light-1 build was observed in two fresh processes without asset changes.\nAn abrupt early teleport produces brief soft cliff textures. A gradual offshore-to-arch\ncamera lead-in reaches the same view with sharp detail; first and settled captures agree.\nNo streaming setting or production change is justified by this observation.\n\nThe 181-pose lead-in is a diagnostic visibility proxy, not a played flight or taxi.\nThe initial black player view is the intended desktop suspension/fade awaiting input.\nNo headset, frame-budget, complete motion or final AAA acceptance is claimed.\n\nA dark dotted line across distant water is newly recorded as NI-V114-HORIZON-01; its\ncause is not yet attributed. The exact next investigation and image list are in\n`artifacts/islands/island_02/startup-readiness-v001/visual-review.json`.\nRaw runs and CSV traces remain in the two hashed gates/journey-package runtime folders.\n')
print(json.dumps(dict(result=review['result'],owners=owners,archived_images=sum(map(len,selected.values())),raw_files=len(evidence))))
