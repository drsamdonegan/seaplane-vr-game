from pathlib import Path
import json
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
assert read(H/'launcher-selection.json')['result']=='CURRENT_INTEGRATED_BUILD_SELECTED'
run=R/'gates/journey-package/runtime-reflected-caustics-review-1';metrics=read(run/'metrics.json')
timing=', '.join(x['view']['name']+' '+str(round(x['statistics']['GPUTime']['median'],3))+'ms' for x in metrics['views'])
note='''**AAA95 — flowing reflected cliff caustics delivered; NI-AAA ACTIVE / PROGRESS.**
Explicit NI-D12 request implemented. ReflectedCaustics02 adds large, gently flowing
ripple light to lower lagoon-facing cliffs, fading with height/distance. Reuses the
original project-authored64frame atlas;14second morph plus slow drift, blended
vertical projections. Existing rock detail stays visible. This is an artistic
reflected-light approximation, not a full physical caustic simulation.

01 rejected as too small/sparkly;02 retains broader softer connected light ribbons.
Native original/candidate wall, waterline, corrected right context and fresh saved
wall inspected. First right framing was too close; corrected camera only. Fixed
native camera41captures, actual0/20/40 inspected, prove visible changing light shape.
ABAB600frames each near-right-cliff GPU16.6687/16.62615/16.6178/16.69735ms;
paired-0.04255/+0.07955ms. Narrow editor comparison only; raw timings retained.

All original limestone graph nodes/settings/outputs and inherited parameters exact;
new emissive output only.625actor world differs from AAA94 only at limestone slot0.
M_ReflectedCaustics02 hash23a70405, MI02 af44a955, graph68c6df8e. Four versioned assets
retained; selected02 explicitly compiled/saved. In-place map77a4e8cfa75ba4a41e7d8d738a22f7d213889ba5220934684e9f8db009e0bda9;
BuiltData148e438f exact. Fresh20316 world/material/actual wall proof passes with shader
completion before capture. Existing underwater caustic sun function/direction exact.
Accepted cliffs,1757plants,15giant coastal rocks,18.5m/82board jetty, calmer water,
home island and controls preserved. No C++/Blueprint changes.

Both launchers select new-island-reflected-caustics-1/archive/Windows. Previous
lagoon-surface-2 archive retained. Source/cook/archive and integrated dependencies,
normal player/aircraft/gangway and rival startup verified. Four static views each
600pose-verified frames; packaged stationary wall animation and moving waterline
each1200verified frames. Actual sampled images reviewed; no exhaustive temporal pass.
Initial packaged wall000 shot (four frames after the long debug-camera teleport)
has no visible caustics; wall010/090/179 do and show changing shapes. Likely initial
streaming/settling, not causally proven; retain for later continuous arrival review.
GPU medians: '''+timing+'''. Desktop1600x900 D3D11/SM5 only.
No new played arrival, physical stereo90Hz or final AAA visual approval claimed.
569pins,31external,19unrelated and previous checkpoints preserved. Generated build
logs restored exactly. Source/editor/build/runtime owners released.

**Next substantive art action:** review the delivered caustics with the user and
continue coherent beach/shallow/light balance against compact references4/6. Keep
accepted cliff geometry. NI-V56-BED-01 entrance contrast, larger natural canopy/leaf
variation, final played arrival/taxi/escape and stereo/performance remain open.
Prior slope/water21/22/23,WET/HALF and CoherentShallows18 remain rejected; revisit
only with new causal evidence. Avoid reverting to unrelated tiny prop edits.

Read reflected-caustics-v001/AUTHORING.md and RESUME.md plus
docs/audits/new-island/2026-09-21-reflected-caustics/. Do not rerun setup,PREPARE,
PREPARE_V2,promotion,prepare-delivery,build or selector mutation: receipts exist.
Fresh review uses serial ART_ROCK_PATCH_REFLECTED_CAUSTICS1_OPEN_PRODUCTION,
VERIFY_ASSETS,VIEW_* and CLOSE with a unique owner and actual image inspection.
The full AAA-01..08 goal remains active; NI-D12 delivery does not complete it.
'''
(H/'final-note.md').write_text(note,encoding='utf-8');print('AAA95_DELIVERY_NOTE_WRITTEN')
