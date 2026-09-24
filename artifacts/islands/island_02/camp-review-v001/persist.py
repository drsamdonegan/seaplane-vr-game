"""Refresh the single goal queue from completed delivery evidence."""
from pathlib import Path
import json
H=Path(__file__).parent;R=H.parents[3];A=R/'docs/audits/new-island/2026-09-21-camp-review'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
assert read(H/'ownership-released.json')['result']=='ALL_OWNERS_RELEASED';assert read(H/'launcher-selection.json')['result']=='CURRENT_INTEGRATED_BUILD_SELECTED'
run=R/'gates/journey-package/runtime-camp-geometry-review-1';metrics=read(run/'metrics.json');gpu=', '.join(v['view']['name']+' '+str(round(v['statistics']['GPUTime']['median'],3))+'ms' for v in metrics['views'])
note='''**AAA90 — camp geometry delivered; NI-AAA ACTIVE / PROGRESS.**
Previous goal turn PROGRESS: AAA89 saved Tent02/Bedroll04 study and source/fidelity
checks. This turn fresh-opened that study, reviewed actual approach/orbit samples,
measured ABAB cost, and integrated exactly two mesh bindings. Tent02 adds modest
canvas sag/gathering and seam thickness; Bedroll04 fixes the existing inward-facing
body/strap defect and adds spiral ends. Cloth still looks simplified; not final AAA.

Production map SHA7dcc5ee2ae42b637508666f93673f5741bbfcdfc94945514931a6952c680ab9d,
BuiltData148e438f unchanged,622actors. Rollback7cb9e738 in camp-review-v001/
JourneyBeforeCampGeometry.umap.rollback. Source04 SHA9911413e remains pinned in
camp-geometry-v002; Tent02/Bedroll04 only. Do not promote rejected Bedroll02/03.
Cloth02, crate, home island, accepted cliffs/trees/water,15giant coastal rocks and
18.5m/82-board jetty preserved.45paired route rays,6peg samples,2prop collision hits
pass; full aircraft/player navigation is not inferred. Saved/reopened and fresh
production Unreal11128 verified. Unreal440/11128 and build/runtime owners released.

Editor approach42frames and terrain-following orbit43frames retained,6samples
inspected. First two camera paths rejected for tent/terrain penetration, not scene
defects. Final orbit uses65terrain samples; its sample-seconds field has a logging
bug, with frame/position/fraction and host timing valid. Future helper corrected.
ABAB600frames each GPU medians8.1146/8.06965/8.1439/8.10645ms: no measurable increase
in this mono test. Original first phase2.05s FrameTime hitch retained.

Both launchers now select D:/SeaplaneVR-Builds/new-island-camp-geometry-1/archive/Windows.
Previous coastal-boulders archive retained. Full source/cook/archive verification,
integrated dependencies, normal player/aircraft/gangway and rival startup pass.
Three packaged camera views and six motion samples inspected. Each static view has
600camera-verified CSVframes; each approach/orbit1200verified frames. GPU medians:
'''+gpu+'''. Desktop1600x900D3D11SM5 only; raw hitches retained.
No played arrival/taxi/escape, physical headset90Hz, full temporal or final AAA pass.
569protected pins (declared map change excepted),31external,19unrelated files and
all prior checkpoint content preserved. First package preflight used unsupported
PowerShell5.1 and exited before launch; preserved and recovered with PowerShell7.

**Next art action:** return to the largest trees/beach/water/lighting gaps. Inspect
fresh aerial and waterline canopy views against the compact-island references,
rank remaining repeated silhouettes, sparse transitions and colour/shadow issues,
then make a substantive vegetation/environment revision from current assets. Keep
accepted cliffs, compact arch topology and navigable route. Do not spend another
turn merely repeating camp checks or tiny cloth colour changes; camp finish remains
backlog alongside the broader scene. Read camp-review-v001/AUTHORING.md for delivery
scope, failure records and exact evidence. No blocker; full AAA-01..08 stays active.

NI-V56-BED-01 entrance contrast remains open. Prior slope/water21/22/23 and WET/HALF
material trials did not solve it; do not repeat without new evidence. Full reference,
canopy density/cost, beach/contact, integrated light, played arrival/taxi/escape and
final stereo/performance review remain. Evidence: camp-review-v001 and
docs/audits/new-island/2026-09-21-camp-review.
'''
(H/'RESUME.md').write_text(note,encoding='utf-8');(A/'README.md').write_text('# Camp geometry delivery\n\n'+note,encoding='utf-8')
state=R/'docs/goals/GAME-STATE.md';s=state.read_text(encoding='utf-8');start=s.index('Updated 2026-09-21. **NI-AAA priority:');end=s.index('**AAA85 ',start);state.write_text(s[:start]+'Updated 2026-09-21. **NI-AAA priority: AAA90 camp delivery complete; canopy/environment comparison next.**\n\n'+note+'\n'+s[end:],encoding='utf-8')
prompt=R/'docs/goals/NEW-ISLAND-PROMPT.md';s=prompt.read_text(encoding='utf-8');start=s.index('**AAA89 ');end=s.index('**AAA85 ',start);prompt.write_text(s[:start]+note+'\n'+s[end:],encoding='utf-8')
attrs=R/'.gitattributes';s=attrs.read_text(encoding='utf-8')
for pattern in ('artifacts/islands/island_02/camp-review-v001/*.gz','artifacts/islands/island_02/camp-review-v001/*.rollback','artifacts/islands/island_02/camp-review-v001/*.csv','docs/audits/new-island/2026-09-21-camp-review/*.png'):
 line=pattern+' filter=lfs diff=lfs merge=lfs -text'
 if line not in s:s+='\n'+line+'\n'
attrs.write_text(s,encoding='utf-8')
