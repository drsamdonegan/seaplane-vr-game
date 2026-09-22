from pathlib import Path
import json
H=Path(__file__).parent; R=H.parents[3]
block='''**AAA151 - softer lagoon lighting delivered; NI-AAA ACTIVE.**
H151=artifacts/islands/island_02/lagoon-light-delivery-v001; parent c7b4094b.
Read H151/REVIEW.md. Production 625-actor world changes exactly one field:
Island02_CoveFill_BeachBounce intensity 3 -> float32 .8999999761581421.
Map SHA 3dee2a6478a8d871e0c30487a072e59411d0e03d5b3fe85a4bed6b1173ad501c;
rollback cae475a6 retained. Save/reopen and fresh native verification passed.
Current playable archive D:/SeaplaneVR-Builds/new-island-lagoon-light-1/archive/Windows;
both playtest launchers selected and verified. Previous shore-release-2 retained.
Build 0 errors/6 reviewed warnings; full source/cook/archive reverified after runtime;
653 cook dependencies exact. All 24 selected packages, source/BuiltData, 19 unrelated
tracked and 31 external files preserved. Native owners 8916/16264/10544 and runtime
23244/17936 closed; ports 8000/9876 free; no GPU owner or active execution handle.
Three packaged views opened: waterline, beach_to_water, home_water. Startup and combat
startup contracts passed. Moving review: 600 CSV frames/120 distinct actual poses,
16 screenshots retained, 000/040/080/120 opened. Native moving samples retained too.
Limit: sampled diagnostic camera motion, not continuous footage or played arrival.
csv.Benchmark=0 confirmed. Desktop GPU median/p95 ms: lagoon 10.0946/10.2133,
beach 11.8713/11.9746, home 12.5614/12.8675. No VR 90Hz/performance-improvement claim.
Cliff caustics remain moving and readable; reduced fill restores shaded wall depth.
NEXT evaluate user feedback on this delivered build; if continuing art independently,
use the retained current three-view review to choose one unresolved reference mismatch.
Do not repeat the intensity sweep, rejected bedrock/scatter, or unchanged timing loop.
Underwater bank contour remains a visual limitation; rejected AAA147/149 mechanisms
must not be revived. Final user visual approval, played arrival/berth and stereo exits
remain open. Existing PSVR2 setup is complete; do not ask to repeat setup.
'''
p=R/'docs/goals/GAME-STATE.md'; t=p.read_text(encoding='utf-8'); a=t.index('**AAA151 -'); b=t.index('**AAA150 -',a); p.write_text(t[:a]+block+'\n'+t[b:],encoding='utf-8')
(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_text('# Resume NI-AAA\nRead CLAUDE.md, goal and GAME-STATE.\n\n'+block,encoding='utf-8')
notes=json.loads((H/'recovery-notes.json').read_text()); notes.update(motion3_sampling='22 frames cover 0..1, but first capture delayed 11 seconds; largest fraction gap .66146. Combined runs are sampled review, not continuous capture.',transport_shutdown='Successful captures subsequently printed Session termination failed:202; restored world verified independently.',restore_wrapper='Host LASTEXITCODE check after successful PowerShell restore falsely threw; actual ALL_19_UNRELATED_FILES_EXACT receipt inspected before proceeding. Restoration not repeated.')
(H/'recovery-notes.json').write_text(json.dumps(notes,indent=2)+'\n',encoding='utf-8')
attrs=R/'.gitattributes'; t=attrs.read_text(); prefix='artifacts/islands/island_02/lagoon-light-delivery-v001/'
assert prefix not in t
t+='\n'+prefix+'** -text whitespace=cr-at-eol\n'
for ext in ['png','gz','zip','rollback','csv']:t+=prefix+'*.'+ext+' filter=lfs diff=lfs merge=lfs -text\n'
t+=prefix+'*.log -text -whitespace\n'; attrs.write_text(t,encoding='utf-8')
print('Final checkpoint and artifact attributes written.')
