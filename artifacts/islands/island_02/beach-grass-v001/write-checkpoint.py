"""Write the durable state after native and current-package review has passed."""
from pathlib import Path
import json
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;A=R/'docs/audits/new-island/2026-09-19-beach-grass'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
saved=read(H/'saved-manifest.json');package=read(H/'package-reverified.json');run=R/'gates/journey-package/runtime-beach-grass-review-1';metrics=read(run/'metrics.json');preserved=read(A/'preservation.json');evidence=read(A/'evidence-manifest.json');owners=read(H/'final-owners.json')
assert saved['result']=='BEACH_GRASS_FRESH_EDITOR_VERIFIED' and package['result']=='CURRENT_ARCHIVE_SOURCE_COOK_REVERIFIED'
assert read(H/'launcher-selection.json')['result']=='CURRENT_REVIEW_BUILD_SELECTED' and read(run/'startup-contract.json')['result']=='PASS'
assert not owners['owners'] and not owners['listeners'];assert read(H/'unrelated-preservation.json')['result']=='SEVEN_UNRELATED_EDITS_EXACT'
timing=', '.join(f"{x['view']['name']} {x['statistics']['GPUTime']['median']:.4f}ms" for x in metrics['views'])
block=f'''**Current AAA-23 / BeachGrass01, from verified ca81a725.**
Previous goal turn AAA-22 classified PROGRESS; NI-AAA remains ACTIVE.
[Native and packaged review](../audits/new-island/2026-09-19-beach-grass/README.md).

283 beach clumps now use .55/.55/.40 of their previously tripled scale: approximately
12–65cm high, with roots25mm below current sand. Existing X/Y, headings, variants and
all mesh/material data retained; all4,606 canopy grass and7,627 other source poses exact.
Source beach-grass-v001/DriftwoodCove_BeachGrass01.blend, SHA {saved['source_sha256']}.
All584 native actors,1,162 canopy plants,1,855 pebbles, accepted cliffs/contact mask,
camp, jetty, water physics, controls and home observations retained. Only283 grass scale/Z
fields and a cube-only water material binding change. No new grass actors or collision.

Map SHA {saved['map_sha256']}; saved by{saved['save_pid']}, fresh-verified by{saved['pid']}.
BuiltData148e438f... unchanged. Reflection06 is1024px/face; no live capture remains.
Read beach-grass-v001/AUTHORING.md and receipts. Four candidate stills and3 of43 actual
motion frames inspected; lossless animation preserves pixels/timings. Proportions improved;
fine segmented blade edges and weak intermediate-distance coverage remain OPEN.
Source diffuse/alpha images inspected: black diffuse padding is present, but its causal
contribution is only a hypothesis until a controlled native comparison.

Four600-frame ABAB captures:318draws unchanged; GPU-.155/-.762ms noisy, basepass+.021/+.076ms.
First run stopped before capture on over-strict transform digests. Read-only recovery
measured floating point decomposition errors; run2 permits <1e-12 only on283 owned
transforms (actual maximum1.56e-15), positions/all other fields exact. No performance gain
or headset-budget claim. Source saved/reopened; no C++/Blueprint changes.

Both launchers select **{package['archive']}**; previous BeachFoot build retained.
Full source/cook/archive checks pass after runtime review. Package receipt SHA
{package['package_sha256']}. Three packaged camera pairs/600-frame CSVs and normal startup
pass. GPU medians: {timing}.1600x900 D3D11/SM5 RTX3070 mono; no played arrival/stereo acceptance.
{preserved['asset_and_config_files_exact']} focused original asset/config/source hashes and seven unrelated edits exact.
All owners/listeners closed. Evidence:{len(evidence['entries'])} raw entries,{len(evidence['images'])} images,
{sum(x['actual_viewed'] for x in evidence['images'])} actually inspected. Final whole-environment/user acceptance remains open.

'''
next_action='''**Exact next action:** continue BEACH-GRASS-01 with source-aware blade-edge/coverage
refinement. The proportion pass is retained; do not enlarge clumps again. Read
beach-grass-v001/next-coverage-study.json. Inspect native texture filtering/mips/alpha and
source UV/blade/LOD correspondence, then compare one isolated beach-only candidate in
matched close/mid views and motion. Black source diffuse padding is a hypothesis for dark
edges, not an established cause. Preserve original shared assets and exact4,606 canopy
grass; split the283 beach subset into its own groups only if a local material/mesh needs it.
Keep central path/camp/pebbles, BeachFoot02 contact mask, accepted cliffs, canopy AO/LODs,
water/jetty physics and controls intact. Do not repeat passing proportions or old contact/
stray-face/wet-scallop repairs. Refresh offline reflection only after retained scene changes.
Then integrate remaining canopy/water art and demonstrate ordinary takeoff, flight,
offshore landing, arch taxi and jetty arrival in the current package with headset timing.
The smooth arch-water strip and static-reflection limitations remain; respect failed water
studies. Final visual/user review required; NI-AAA remains active.

'''
for name,end in [('GAME-STATE.md','**Parent AAA-10'),('NEW-ISLAND-PROMPT.md','Follow AAA-01')]:
 p=R/'docs/goals'/name;text=p.read_text()
 if name=='GAME-STATE.md':
  a=text.index('**Current AAA-23 /');b=text.index('**Previous AAA-22 /',a);text=text[:a]+block+text[b:]
 else:
  marker='**Current AAA-22 /';assert text.count(marker)==1;text=text.replace(marker,'**Previous AAA-22 /',1);a=text.index('**Previous AAA-22 /');text=text[:a]+block.replace('../audits/','docs/audits/')+text[a:]
 text=text.replace('Both launchers select **D:\\SeaplaneVR-Builds\\new-island-beach-foot-1\\archive\\Windows**','Former AAA-22 launcher selection: **D:\\SeaplaneVR-Builds\\new-island-beach-foot-1\\archive\\Windows**')
 a=text.index('**Exact next action:**');b=text.index(end,a);text=text[:a]+next_action+text[b:];text=text.replace('Current ShoreFinish01 source','Earlier ShoreFinish01 source');p.write_text(text)
(A/'README.md').write_text(f'''# BeachGrass01 — lower, more natural beach planting

The283 beach grass clumps now sit lower among the pebbles, keeping the beach open.
Their previous triple enlargement produced31–161cm reeds; this revision gives approximately
12–65cm clumps with broader proportions. The original scanned variants and placement
positions remain. Fine blade edge/coverage quality still needs work; NI-AAA is active.

![Current packaged beach grass](packaged-pebble_close.png)

[Before](before-close-pebble_close.png) · [Matched current native view](candidate-close-pebble_close.png)
· [Moving camera evidence](beach-candidate-motion.webp) · [Current lagoon](packaged-beach_to_water.png).

All4,606 upper-island grass instances,1,162 canopy plants,1,855 pebbles, accepted cliffs,
beach contact, camp and jetty remain intact.283 grass scale/Z fields change; no added
grass actors or collision. Static lagoon reflection06 is refreshed to match the scene.
The saved source and fresh Unreal reopen pass. Both launchers select
`{package['archive']}`. Source/cook/archive and normal player/aircraft/ramp startup checks pass.

Three packaged camera views each have600-frame captures: {timing}. These are1600x900
mono D3D11/SM5 RTX3070 measurements, not flown-arrival or headset acceptance. Editor
ABAB tests show318draws in every phase, noisy GPU changes and+.021/.076ms basepass.
The first profiler attempt's harmless transform roundtrip mismatch and its measured,
scoped recovery are documented in AUTHORING.md; no unreported broader state normalization.

Four candidate stills and three sampled frames of43 actual editor frames were inspected.
The animation preserves all native pixels and capture intervals; it is sparse camera
evidence, not full-rate gameplay. Raw tools, failed attempts, images and CSVs are retained
in the verified evidence archive. Next: isolate the remaining fine-edge/coverage issue
without changing the original shared grass assets or returning to oversized plants.
''')
print('GAME-STATE, resume prompt and review updated for retained BeachGrass01')
