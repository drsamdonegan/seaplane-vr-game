"""Persist the verified working revision and the next art action."""
from pathlib import Path
import json
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;A=R/'docs/audits/new-island/2026-09-19-crest-waves'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
assert read(H/'saved-manifest.json')['result']=='WATER_FILTER_FRESH_EDITOR_VERIFIED'
assert read(H/'package-reverified.json')['result']=='CURRENT_ARCHIVE_SOURCE_COOK_REVERIFIED'
assert read(H/'launcher-selection.json')['result']=='CURRENT_REVIEW_BUILD_SELECTED'
assert read(A/'preservation.json')['unrelated_edits_exact']==7
assert not read(H/'final-owners.json')['owners'] and not read(H/'final-owners.json')['listeners']
evidence=read(A/'evidence-manifest.json');saved=read(H/'saved-manifest.json')
block=f'''**Current AAA-27 / CrestWaves, from verified f39400ec.**
Previous AAA-26 turn classified PROGRESS; NI-AAA remains ACTIVE.
[Native and packaged review](../audits/new-island/2026-09-19-crest-waves/README.md).

Six smoothly warped crossing wave packets29–190cm replace the destination's four
noise-gradient layers in Custom14. Curved reflection crests reduce long straight strokes
in reviewed bowl/moving views. This is a modest ripple refinement, not an arch-band fix.
Only one sea material binding changes. All593 actors/placements otherwise exact:
1,162plants,4,889grass clumps,1,855pebbles,124submerged stones, accepted cliff/beach,
jetty/camp, home, physical water and controls remain. No C++/BP/geometry changes.

H=artifacts/islands/island_02/water-filter-v001; native WaterFilter_V1Trial.
M_CrestWaves/MI_CrestWaves are retained; nine other material pairs remain unassigned.
Single local code change, instance values, texture-object pointers and normal transform
verified. Reflection08 and BuiltData148e438f... unchanged; no new cube capture.
ReefShelf01 source f3b42177... and CrownLOD70cb1024... remain authoritative.
Save17712/fresh3400 verified and closed. Map SHA {saved['map_sha256']}.

Reflection/mip/depth/emission trials did not resolve the arch strip and are rejected.
NoManual retains lit fallback specular; it does not prove a solely optical-depth cause.
One failed partial CustomInput construction was removed; completed parents compiled.
Read AUTHORING.md, visual-review.json and scope-proof.json. Do not repeat the rejected
controls without a distinct hypothesis. First home baseline was under-streamed;
settled original-home-2 and crestwaves-home-1 inspected. No animated pixel identity claim.

42candidate/41original moving native frames retained;3/21/40 inspected each. Lossless
candidate animation13.239s. Fixed-camera4x600 ABAB GPU medians11.7404/11.6843/11.68005/
11.70995ms; no consistent large total increase. Last-phase named subpass counters contain
zeros; not usable as0ms evidence. No full-rate, flown arrival or headset90Hz claim.

Both launchers select **D:/SeaplaneVR-Builds/new-island-crest-waves-2/archive/Windows**;
prior ReefShelf01 archive preserved. Full source/cook/archive recheck, normal packaged
startup and both launcher dry runs pass. Packaged bowl/arch/shelf inspected;600-frame
GPU medians8.71065/9.17350/5.53885ms at1600x900 D3D11/SM5 RTX3070 mono. Not comparative
runtime/headset evidence. Package attempt1 refused prelaunch during editor exit;
attempt2 passed. Evidence{len(evidence['entries'])} raw entries,{len(evidence['images'])} images,
{sum(x['actual_viewed'] for x in evidence['images'])} actually inspected.66 protected file hashes and7unrelated edits exact.
No GPU owners/listeners remain. Scoped checkpoint receipt:
gates/mcp/aaa27-crest-waves-checkpoint/checkpoint-head-verified.json.

**Next art action:** inspect the current canopy from aerial, rim and waterline cameras
against original4/5/7 and later1/4. Address remaining leaf-card lighting/edge noise in a
bounded destination-only revision; preserve placements, roots and the accepted tree
silhouettes. Then integrated close beach/jetty/camp review. Keep the arch reflection
defect OPEN; do not substitute repeated ripple/colour tweaks for its eventual resolution.
Retain the accepted compact landform, cliff material, route and current delivered build.

'''
p=R/'docs/goals/GAME-STATE.md';s=p.read_text();a=s.index('**Current AAA-27');b=s.index('**Previous AAA-26',a);p.write_text(s[:a]+block+s[b:])
p=R/'docs/goals/NEW-ISLAND-PROMPT.md';s=p.read_text();a=s.index('**Current AAA-26');s=s[:a]+block+s[a:].replace('**Current AAA-26','**Previous AAA-26',1);p.write_text(s)
p=A/'README.md';s=p.read_text();a=s.index('Package and launcher receipts');b=s.index('\n## Remaining work',a);delivery='''Both launchers now select `D:/SeaplaneVR-Builds/new-island-crest-waves-2/archive/Windows`.
Saved assets, fresh reopen, full source/cook/archive checks, normal packaged startup and
launcher dry runs pass. The prior ReefShelf01 archive remains available.

![Packaged lagoon](packaged-bowl_waterline.png)

![Packaged clear shallows](packaged-reef_close.png)

Packaged600-frame GPU medians: lagoon8.71065ms, arch9.17350ms, shelf5.53885ms.
1600×900 D3D11/SM5 RTX3070 mono; these are not comparative or headset timings.
All66 protected file hashes and7 unrelated edits remain exact. No GPU owners remain.
The first package attempt stopped before launch during editor exit; attempt2 passed.
''';p.write_text(s[:a]+delivery+s[b:])
print('Verified CrestWaves checkpoint and next action written')
