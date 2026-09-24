"""Write the durable handoff only from completed delivery receipts."""
from pathlib import Path
import json
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;A=R/'docs/audits/new-island/2026-09-19-beach-scatter';run=R/'gates/journey-package/runtime-beach-scatter-review-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
saved=read(H/'saved-manifest.json');package=read(H/'package-reverified.json');metrics=read(run/'metrics.json');evidence=read(A/'evidence-manifest.json');preservation=read(A/'preservation.json');source=read(H/'source-reopened.json')
assert saved['result']=='BEACH_SCATTER1_FRESH_EDITOR_VERIFIED' and source['result']=='BEACH_SCATTER1_FRESH_SOURCE_POSES_VERIFIED'
assert read(H/'launcher-selection.json')['result']=='CURRENT_REVIEW_BUILD_SELECTED' and read(run/'startup-contract.json')['result']=='PASS'
timing=', '.join(f"{r['view']['name']} {r['statistics']['GPUTime']['median']:.4f}ms" for r in metrics['views']);viewed=sum(x['actual_viewed'] for x in evidence['images'])
block=f'''**Current AAA-21 / BeachScatter01, from verified f8c55c42.**
NI-AAA ACTIVE; PROGRESS: graded, size-varied limestone pebbles and refreshed lagoon reflection.
[Native and packaged review](../audits/new-island/2026-09-19-beach-scatter/README.md).

393 isolated grey pebbles replaced by 1,855 source-authored placements on the current
ShoreFinish sand. Four original meshes reused; all four HISM groups remain NoCollision.
Warm/chalk/grey scanned stone grain, material03, is retained. Trial01 was too white;
02 too cool; both unassigned. The central 14 m walking strip and 6 m camp radius remain clear.
Each stone intersects the actual sand surface. The other 6,055 source objects and terrain
mesh/UV/normal/pose signatures are exact. Fresh Blender {source['pid']} verifies every pebble
pose; maximum scale roundtrip error 1.13e-7. Source SHA {saved['source_sha256']}.

Map SHA {saved['map_sha256']}; saved by {saved['save_pid']}, fresh-verified by {saved['pid']}.
BuiltData 148e438f... unchanged. Full world comparison permits only four pebble groups'
poses/counts/materials and one water material binding. All 584 actors and 1,162 canopy
instances, accepted cliffs, grading, grass, camp, jetty and home observations preserved.
Read beach-scatter-v001/AUTHORING.md, scope-proof.json and source-reopened.json.
Expected pose-digest omission in first APPLY was repaired from verified poses without
mutating the scene. No broader normalization. HISM profiler roundtrip precision checked.

Offline 1024px-per-face reflection04 includes the current beach; copied water graph/parameters
are exact except the explicit cube pointer. No live capture actor or global renderer change.
Ten native stills and samples 3/13/23/33/41 from 43 moving-camera frames were inspected.
Lossless motion pixels/timings verified; sparse mono evidence, not full-rate gameplay.
ABAB run2 records original 393 and candidate 1855 counts/materials/poses per phase,
four 600-frame captures and 304 draws. Basepass median increases .023/.025ms; whole GPU
totals are noisy and do not establish a speed improvement. Run1's bindings=0 metadata
bug is superseded by run2. No stereo 90Hz claim. Engine debug-view fallback is pre-existing.

Both launchers select **{package['archive']}**; prior JettyFinish archive retained.
Full source/cook/archive verification passes after runtime review. Package receipt SHA
{package['package_sha256']}. Three packaged camera pairs, three 600-frame CSVs and normal
explorer/aircraft/lowered-ramp startup pass. GPU medians: {timing}.
1600x900 D3D11/SM5 RTX3070 mono; no played arrival or headset acceptance.
{preservation['files_exact']} prior protected files exact; only map and two selectors changed.
Seven unrelated edits exact. All authoring/game owners/listeners closed. Evidence retains
{len(evidence['entries'])} raw entries and {len(evidence['images'])} images; {viewed} images actually inspected.
No C++/Blueprint changes. Final user/environment/playable/headset acceptance remains open.

'''
next_action='''**Exact next action:** diagnose and refine BEACH-FOOT-01, the existing jagged/stretched
beach-to-cliff contact strip visible behind the new pebbles. Read beach-scatter-v001/
AUTHORING.md, visual-review.json and next-contact-survey.json; inspect the actual current
source/native transition before editing. Source region x[-36,-12],y[226,241],z[.7,4]m
contains 605 steep sand triangles (~13.95m2), but this is orientation, not proven attribution
to every listed face. Preserve accepted upper cliff geometry/material and beach grading;
prefer a local beach contact/material correction if the native diagnosis supports it.
Keep the 1,855 current stone placements, camp/central route, canopy AO/roots/LOD, physical
water and jetty geometry/motion intact. Do not repeat old whole-beach normal, two-stray-face
or scalloped wet-slope fixes. Beach grass close readability and smooth arch-water strip
remain open; respect the recorded failed water studies. Refresh the local static cube
after substantive retained scene changes. Then demonstrate ordinary takeoff, flight,
offshore landing, arch taxi and jetty arrival in the current package, and measure headset
performance. Final environment and user visual review remain required.

'''
for name,end in [('GAME-STATE.md','**Parent AAA-10'),('NEW-ISLAND-PROMPT.md','Follow AAA-01')]:
 p=R/'docs/goals'/name;text=p.read_text()
 if name=='GAME-STATE.md':
  a=text.index('**Current AAA-21 /');b=text.index('**Previous AAA-20 /',a);text=text[:a]+block+text[b:]
 else:
  marker='**Current AAA-20 /';assert text.count(marker)==1;text=text.replace(marker,'**Previous AAA-20 /',1);a=text.index('**Previous AAA-20 /');text=text[:a]+block.replace('../audits/','docs/audits/')+text[a:]
 text=text.replace('Both launchers select **D:\\SeaplaneVR-Builds\\new-island-jetty-finish-1\\archive\\Windows**','Former AAA-20 launcher selection: **D:\\SeaplaneVR-Builds\\new-island-jetty-finish-1\\archive\\Windows**')
 a=text.index('**Exact next action:**');b=text.index(end,a);text=text[:a]+next_action+text[b:];p.write_text(text)
(A/'README.md').write_text(f'''# BeachScatter01 — graded limestone pebbles

The beach now has smaller stones mixed through the sand, with varied warm limestone tones
and scanned grain. The isolated grey clusters are replaced while the camp and walking route
stay open. This is a working art refinement; NI-AAA remains active.

![Current packaged beach close-up](packaged-pebble_close.png)

[Before](baseline-close-1-pebble_close.png), [shore view](packaged-beach_detail.png),
[lagoon view](packaged-beach_to_water.png), [moving close-up](beach-candidate-motion.webp).

1,855 source-fitted pebbles replace 393. Four original meshes and their NoCollision settings
are preserved. Every stone intersects current sand; 6,055 other source objects and terrain
are unchanged. Source and native poses pass, including fresh Blender and Unreal reopen.
Native changes are confined to four pebble groups and the refreshed static reflection cube.
Cliffs, trees, water geometry/parameters, controls, camp and jetty remain intact.

Material01 was too bright and 02 too cool; retained 03 adds warm variation and finer grain.
The reflection is rebaked from this scene at 1024px per face; no per-frame capture.
The [scope proof](../../../..//artifacts/islands/island_02/beach-scatter-v001/scope-proof.json)
documents graph/parameter/pose checks and their limits.

Both launchers select `{package['archive']}`. Full source/cook/archive and startup checks
pass. Three diagnostic camera pairs and 600-frame CSVs pass; GPU medians: {timing}.
These are 1600x900 mono RTX3070 measurements, not headset or a flown arrival.
Editor paired basepass changes are about +.023/+.025ms with 304 draws. Whole GPU medians
are noisy; no speed improvement claim. The initial profiler metadata issue was corrected
and repeated with actual per-phase counts/material/pose readback.

43 native moving frames are preserved at their original timings, with five inspected samples.
This does not prove full-rate flicker or played movement. Evidence retains {len(evidence['entries'])}
raw entries and {viewed} inspected images. [Preservation](preservation.json) verifies
{preservation['files_exact']} prior files unchanged, with only the map and two selectors changing.
The prior playable archive and seven unrelated edits are retained.

Next: the jagged beach-to-cliff contact strip (BEACH-FOOT-01), visible behind these pebbles.
The existing grass readability and arch-water strip, played arrival, headset and final user
visual acceptance also remain open. Source/map/package hashes are in GAME-STATE and the
saved manifests; this page does not declare the environment complete.
'''.replace('../../../..//artifacts','../../../../artifacts'))
(H/'in-progress.md').write_text('AAA-21 delivered. Read GAME-STATE and AUTHORING.md. All owners closed; NI-AAA active. Checkpoint verification: gates/mcp/aaa21-beach-scatter-checkpoint/checkpoint-head-verified.json.\n')
print(json.dumps(dict(updated=True,archive=package['archive'],timings=timing,viewed=viewed)))
