"""Publish the delivered state only after current package and review evidence exists."""
from pathlib import Path
import json
H=Path(__file__).parent;R=H.parents[3];A=R/'docs/audits/new-island/2026-09-21-woodland-delivery'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
for name,result in [('launcher-selection.json','CURRENT_INTEGRATED_BUILD_SELECTED'),('package-reverified.json','CURRENT_ARCHIVE_SOURCE_COOK_REVERIFIED'),('preservation.json','INTEGRATED_PRESERVATION_PASS'),('ownership-released.json','ALL_AUTHORING_OWNERS_RELEASED')]:assert read(H/name)['result']==result
metrics=read(R/'gates/journey-package/runtime-understorey-review-1/metrics.json')
gpu=', '.join(x['view']['name']+' '+str(round(x['statistics']['GPUTime']['median'],3))+'ms' for x in metrics['views'])
note='''**AAA92 — woodland understorey delivered; NI-AAA ACTIVE / PROGRESS.**
Previous goal turn PROGRESS: all-LOD source contact checked and coastal rocks retained.
420low shrubs from Understorey02 now form irregular woodland-margin patches in the
production map. Three new HISM groups use original meshes/materials and distance
scale0.2;625actors/1757plants. All622previous actor fields and1337plants remain exact.
Accepted cliffs, compact arch,15giant coastal rocks,18.5m/82board barrel jetty,
home island, controls and unrelated combat work preserved.

Production SHAa8a6b77944d156803d899263e1e0755af01d0e0254727b99fd8e8ecac04dbbc5;
BuiltData148e438f unchanged. Source1776b9a7 stays in woodland-review-v001. Four LOD
foundations:88,743unique samples below terrain.45paired route rays match; these
are not a physical aircraft sweep or played arrival. Fresh production editor2264
verified full saved world and waterline. Native close descent39frames,8samples
inspected plus aerial/waterline. Modest retained margin improvement, not final canopy.

First SaveAs promotion deleted destination BuiltData. Editor22388closed; exact
accepted map/BuiltData restored from rollback/filteredGit. Corrected integration
reproduced3groups in-place. New editor BillboardComponent numeric suffixes alone
differed from study and across save; their values matched. Save finalized from its
observed state without replay. Rejected map and failures retained. Editors15620/2264
also closed. Do not replay PROMOTE, SAVE_INPLACE, FINALIZE_SAVE or source authoring.

Both launchers now select D:/SeaplaneVR-Builds/new-island-understorey-1/archive/Windows.
Camp-geometry-1 archive retained. Source/cook/archive hashes and integrated619asset
dependencies verified; normal player/aircraft/gangway and rival startup pass.
Three packaged views inspected with600camera-verified CSVframes each; approach and
close descent each1200verified frames,6actual motion samples inspected.
GPU medians: GPU_METRICS. Desktop1600x900D3D11SM5; raw hitches retained.
Prior hidden/visibleABAB increments0.2456/0.3315ms remain narrow editor evidence.
Close-view shadow median10.58ms is an open cost concern for the finalVR budget.
No played arrival/taxi/escape, full temporal, physical headset90Hz or finalAAA pass.
569pins,31external,19unrelated files and previous checkpoints preserved; generated
build logs restored exactly. Source/native/build/runtime owners released.

**Next substantive art action:** use fresh packaged aerial/waterline views against
compact references4/6 to address the remaining broad composition and water/beach/light
gap. Prioritize the overly uniform/noisy reflected water and shallow/beach transition
with a coherent reference-led study; preserve accepted cliff geometry and home scene.
Do not spend another turn rechecking shrubs or making tiny disconnected camp edits.
Canopy species/leaf finish and larger natural mass variation also remain open.
NI-V56-BED-01 entrance contrast persists; prior slope/water21/22/23 andWET/HALF trials
did not resolve it and must not be replayed without new evidence. Final reference,
played arrival/taxi/escape and stereo/performance remain within fullAAA-01..08.
Read woodland-delivery-v001/AUTHORING.md for ownership, recovery and exact evidence.
No blocker. Full NI-AAA objective remains active.
'''.replace('GPU_METRICS',gpu)
state=R/'docs/goals/GAME-STATE.md';text=state.read_text(encoding='utf-8-sig');a=text.index('Updated 2026-09-21. **NI-AAA priority:');b=text.index('**AAA91 — woodland understorey study saved;',a)
state.write_text(text[:a]+'Updated 2026-09-21. **NI-AAA priority: AAA92 understorey delivered; broader water/beach/light art next.**\n\n'+note+'\n'+text[b:],encoding='utf-8')
(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_text('# Resume NI-AAA\nRead CLAUDE.md, NEW-ISLAND-AAA-GOAL.md and GAME-STATE first.\n\n'+note,encoding='utf-8')
(H/'RESUME.md').write_text(note,encoding='utf-8')
A.mkdir(exist_ok=True);(A/'README.md').write_text('# Woodland understorey delivery\n\n'+note+'\n![Packaged aerial](runtime-understorey-review-1-aerial.png)\n',encoding='utf-8')
print(gpu)
