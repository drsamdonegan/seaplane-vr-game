"""Compose the delivered checkpoint from completed receipts, never inferred passes."""
from pathlib import Path
import json
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
assert read(H/'launcher-selection.json')['result']=='CURRENT_INTEGRATED_BUILD_SELECTED'
static=R/'gates/journey-package/runtime-lagoon-surface-review-1';motion=static.with_name('runtime-lagoon-surface-motion-1')
metrics=read(static/'metrics.json');moving=read(motion/'motion-metrics.json')
timing=', '.join(x['view']['name']+' '+str(round(x['statistics']['GPUTime']['median'],3))+'ms' for x in metrics['views'])
note='''**AAA94 — calmer lagoon surface delivered; NI-AAA ACTIVE / PROGRESS.**
Previous goal turn AAA93 PROGRESS. Saved LagoonSurface01/MI02 is now the production
sea material. Broad lagoon ripples and local reflection roughness reduce fine bright
noise; original colour/depth/foam/physical water and offshore/home formulas remain.
All625actors and component fields match AAA92 except the declared sea material slot.
Accepted cliffs,1757plants,15giant coastal rocks,18.5m/82board/12barrel jetty preserved.

NI-V93-WATER-LOAD-01 resolved as capture readiness: UE5.8 GetStatistics explicitly
finishes missing material shader compilation without PostEditChange or asset resave.
Fresh8136 before/after pixels and fresh5752 ready-first pixels prove the unchanged
saved material renders correctly. The earlier persistence suspicion is superseded;
no serialization defect/cache corruption was demonstrated. Saved parent89e8856e,
MI02 46000c60, graph70aad5f5 remain exact. No recompile/resave/new-instance loop.

In-place save/reopen map82ca519f4367861f382c1d9b9a93ad9edbafcbf324a8edec4a83bd6ce28c03a7;
BuiltData148e438f exact. Fresh7452 verifies the whole world and actual ready waterline.
Native entrance26captures, actual samples0/10/17/25 inspected; no full temporal claim.
All owned editors closed. Build1 preflight stopped while7452 exited; no build launched.
Build2 succeeds. Both launchers select new-island-lagoon-surface-2/archive/Windows;
understorey-1 archive retained. Current source/cook/archive, dependency inventory,
player/aircraft/gangway and rival startup verified. No new C++ or Blueprint changes.

Four packaged stationary views each600pose-verified frames and two180pose moving
paths each1200verified frames; actual reviewed images listed in the audit.
GPU medians: '''+timing+'''. Desktop1600x900 D3D11/SM5 only.
Raw hitches retained; debug-camera movement and frame costs are not played flight,
full temporal review or physical stereo90Hz acceptance. Earlier close-shadow cost
concern remains.569pins,31external,19unrelated and prior checkpoints preserved;
generated build logs restored. Source/editor/build/runtime owners released.

**Next substantive art action — NI-D12:** the user now explicitly requests beautiful
moving/flowing ripple light reflected from lagoon water onto the rock cliff faces.
Build localized above-water reflected caustics with soft fades, natural scale and
gentle motion; preserve existing underwater caustics, accepted rocks and home scene.
Inspect native cliff materials/caustic atlas, then version and review moving views,
save/reopen and deliver the current package. This request is authorized and pending.
Also compare fresh packaged waterline/shore/aerial with compact references4/6 for
coherent beach/shallow/light balance. Calmer water
is a modest retained improvement, not final AAA acceptance. NI-V56-BED-01 entrance
contrast persists. Keep accepted cliff geometry; prioritize the broad shaded-water
and sunlit-beach composition over tiny isolated prop edits. Larger natural canopy
variation and leaf finish remain open. Prior slope/water21/22/23,WET/HALF and
CoherentShallows18 remain rejected; only revisit with a new causal hypothesis.
Final played arrival/taxi/escape, reference review and stereo/performance are open.

Read lagoon-load-v001/AUTHORING.md and RESUME.md plus
docs/audits/new-island/2026-09-21-lagoon-load/. Do not rerun setup/prepare, promotion,
builds or selector mutation. Their receipts exist. Fresh production review uses
serial ART_ROCK_PATCH_LAGOON_LOAD1_OPEN_PRODUCTION, FINISH_SHADER_COMPILATION,
VIEW_* then CLOSE, with a new owner session and actual PNG inspection.
The full AAA-01..08 goal remains active; do not reset it or mark it complete.
'''
(H/'final-note.md').write_text(note,encoding='utf-8')
print('AAA94_DELIVERY_NOTE_WRITTEN')
