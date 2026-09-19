"""Persist the reviewed, packaged working revision and the exact remaining art queue."""
from pathlib import Path
import json
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;A=R/'docs/audits/new-island/2026-09-19-look-integration'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
s=read(H/'saved-manifest.json');p=read(H/'package-reverified.json');run=R/'gates/journey-package/runtime-look-integration-review-1';m=read(run/'metrics.json');keep=read(A/'preservation.json');e=read(A/'evidence-manifest.json');owners=read(H/'final-owners.json')
assert s['result']=='LOOK_INTEGRATION_FRESH_EDITOR_VERIFIED' and p['result']=='CURRENT_ARCHIVE_SOURCE_COOK_REVERIFIED'
assert read(H/'launcher-selection.json')['result']=='CURRENT_REVIEW_BUILD_SELECTED' and read(run/'startup-contract.json')['result']=='PASS'
assert not owners['owners'] and not owners['listeners'];assert read(H/'unrelated-preservation.json')['result']=='SEVEN_UNRELATED_EDITS_EXACT'
timing=', '.join(f"{x['view']['name']} {x['statistics']['GPUTime']['median']:.4f}ms" for x in m['views'])
block=f'''**Current AAA-25 / LookIntegration01, from verified 4afd340c.**
Previous goal turn AAA-24 classified PROGRESS; NI-AAA remains ACTIVE.
[Native and packaged review](../audits/new-island/2026-09-19-look-integration/README.md).

Ten copied leaf materials use pigment multipliers[.70,.87,1.10], reducing the brassy
cast across39 leaf slots/21 groups/1,162 plants. Original.46 transmission, near/far
relative values, AO, normals, alpha, roughness, LODs and all placements retained.
Local water absorption length19m->32m, initial opacity.075->.045; fades to original
response from240m to320m around the destination. The existing sand shelf reads more
gently through water. No new seabed detail, physical depth or ripple changes.
Static cube08 refreshed for actual canopy;1024px/face, no live capture remains.
589 actors exact except declared material bindings. All beach grass,1,855 pebbles,
accepted cliff geometry/material, sand contact, camp/jetty, home and controls preserved.
Read look-integration-v001/AUTHORING.md, scope-proof.json and visual-review.json.

Rejected reflection ellipse105m->190m (flat arch band remains), and.16 transmission
(darkens foliage without solving cast). Trial assets retained unassigned. The ten
Response01 copies contain retained pigment with original transmission, not that trial.
Graph observer omits TextureObject pointers; first scope check caught this; dedicated
live pointer comparison added. Scope2 and fresh verification pass, no scene repair.
Initial home capture had incomplete texture residency; settled retained capture inspected.
Do not claim animated-water pixel identity or final canopy/reflection quality.

Source beach-grass-v001/DriftwoodCove_BeachGrass01.blend unchanged, SHA {s['source_sha256']}.
Separate authoritative CrownLOD source70cb1024... remains; no geometry source fork needed.
Map SHA {s['map_sha256']}; saved by{s['save_pid']}, fresh verified by{s['pid']}.
BuiltData148e438f... unchanged; all18 new packages verified. Native shaders compiled;
no C++ or Blueprint changes.42 actual moving waterline frames retained;3/21/40 inspected,
lossless13.293s animation pixels/timings verified. This is editor camera motion, not flying.

Both launchers select **{p['archive']}**, previous GrassCoverage archive preserved.
Full current source/cook/archive verification and normal packaged startup pass.
Three packaged camera pairs/600-frame CSVs: {timing}.
1600x900 D3D11/SM5 RTX3070 mono; no comparative timing or90Hz headset claim.
{keep['asset_and_config_files_exact']} focused prior asset/config/source hashes and seven unrelated edits exact.
All GPU owners/listeners closed. Evidence:{len(e['entries'])} raw entries,{len(e['images'])} images,
{sum(x['actual_viewed'] for x in e['images'])} actually inspected. Whole goal/user acceptance remains open.

'''
next_action='''**Exact next action:** continue the integrated trees/beach/water art pass from LookIntegration01.
Start with the packaged canopy, shelf and bowl-waterline pictures in the current review,
then the exact references. Largest unresolved water issue is the flat reflection band
under the arch. Prior extent, broad-noise, no-parallax, global recapture and live-planar
trials did not provide an acceptable fix; read their authoring notes before a new method.
Canopy still shows leaf-card shading/high-frequency edges and occasional sparse branch
tips up close. Preserve approved tree shapes and placement; do not return to bulky trees.
Further useful art work is coherent underwater stone/sand detail and shore transitions,
judged together with trees from actual waterline/motion views. Avoid another loop of tiny
pigment or grass gains; make a clear reference-driven improvement and inspect its pixels.
Preserve accepted cliffs, compact arch/taxi depth, sparse beach grass and its five group
mapping, home and controls. Refresh offline reflection only after retained scene changes.
Then demonstrate ordinary takeoff, approximately one-minute flight, offshore landing,
arch taxi and jetty arrival in the current package, with headset timing and user visual
review. No final AAA completion claim until the full goal's acceptance is satisfied.

'''
for name,end in [('GAME-STATE.md','**Parent AAA-10'),('NEW-ISLAND-PROMPT.md','Follow AAA-01')]:
 f=R/'docs/goals'/name;text=f.read_text()
 if '**Current AAA-25 /' in text:
  a=text.index('**Current AAA-25 /');b=text.index('**Previous AAA-24 /',a);text=text[:a]+block+text[b:]
 else:
  assert text.count('**Current AAA-24 /')==1;text=text.replace('**Current AAA-24 /','**Previous AAA-24 /',1);a=text.index('**Previous AAA-24 /');text=text[:a]+block+text[a:]
 a=text.index('**Exact next action:**');b=text.index(end,a);text=text[:a]+next_action+text[b:]
 text=text.replace('current GrassCoverage01 has589 actors','current LookIntegration01 has589 actors')
 # Older delivery records are history, not current launcher instructions.
 a=text.index('**Previous AAA-24 /');b=text.index('**Previous AAA-23 /',a);text=text[:a]+text[a:b].replace('Both launchers select **','Former AAA-24 launcher selection: **')+text[b:]
 f.write_text(text)
(A/'README.md').write_text(f'''# LookIntegration01 — canopy and lagoon colour

The wooded rim has a richer green palette with less brassy yellow. Clearer local water
softens the view into the existing sand shelf, and the lagoon reflection now matches the
trees. The recent beach grass and shoreline detail are preserved. This is a working art
improvement; the full AAA goal remains active.

![Current packaged canopy](packaged-canopy_detail.png)

[Previous canopy](before-canopy-1-canopy_detail.png) · [Matched revised canopy](leaf-palette-canopy-1-canopy_detail.png)

![Current packaged shoreline](packaged-shelf_detail.png)

[Lagoon at water level](packaged-bowl_waterline.png) · [Actual moving camera](lagoon-motion.webp)
· [Beach and jetty](retained-beach-1-beach_to_water.png)

Ten copied leaf materials change pigment only; near/far shading and1,162 plants keep
their geometry and placement. Water transmission changes locally; physical water/depth,
foam, waves, cliffs, beach geometry,1,855 pebbles,4,889 grass clumps and home are retained.
All589 observed actor/component records are exact except declared material bindings.
The offline cube refresh adds no live capture. Native shaders compiled; saved scene
and18 new assets passed fresh-editor verification.

The reflection extent and low-transmission leaf studies were rejected. The flat band
under the arch and leaf-card shading remain visible and recorded. The first home capture
had texture streaming still warming; the settled capture restored the original detail.
Scope checking explicitly reads cube pointers omitted by the shared graph observer.

Both launchers select `{p['archive']}`. Source/cook/archive and normal packaged startup
checks pass. Three600-frame measurements: {timing}. These are1600x900 D3D11/SM5 RTX3070
mono measurements, not comparative performance, flown-arrival or headset acceptance.
The42-frame animation preserves native pixels and capture intervals;3 named frames
were inspected. Full source/evidence and remaining work are preserved in GAME-STATE.
''')
print('Current state, resume prompt and review updated for LookIntegration01')
