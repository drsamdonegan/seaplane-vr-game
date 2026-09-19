"""Persist the actual delivered revision and its remaining visual limitations."""
from pathlib import Path
import json
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;A=R/'docs/audits/new-island/2026-09-19-reef-shelf'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
s=read(H/'saved-manifest.json');p=read(H/'package-reverified.json');run=R/'gates/journey-package/runtime-reef-shelf-review-1';m=read(run/'metrics.json');keep=read(A/'preservation.json');e=read(A/'evidence-manifest.json');owners=read(H/'final-owners.json')
assert s['result']=='REEF_SHELF_FRESH_EDITOR_VERIFIED' and p['result']=='CURRENT_ARCHIVE_SOURCE_COOK_REVERIFIED'
assert read(H/'launcher-selection.json')['result']=='CURRENT_REVIEW_BUILD_SELECTED' and read(run/'startup-contract.json')['result']=='PASS'
assert not owners['owners'] and not owners['listeners'];assert read(H/'unrelated-preservation.json')['result']=='SEVEN_UNRELATED_EDITS_EXACT'
timing=', '.join(f"{x['view']['name']} {x['statistics']['GPUTime']['median']:.4f}ms" for x in m['views'])
block=f'''**Current AAA-26 / ReefShelf01, from verified 4cedcc40.**
Previous AAA-25 turn classified PROGRESS; NI-AAA remains ACTIVE.
[Native and packaged review](../audits/new-island/2026-09-19-reef-shelf/README.md).

124 partly buried limestone stones add visible detail beneath peripheral shallows.
Four new HISM groups reuse four168-triangle meshes; dedicated cool M_ReefStone01
replaces the rejected bright beach material on these groups. Existing589 actors exact,
593 now. All1,162 plants,4,889 grass clumps,1,855 beach pebbles, cliff, beach, jetty,
camp, home, physical water/depth and controls retained. Reflection08 remains unchanged;
no above-water subjects added, so no new reflection capture was needed.

Blender24476 saved/reopened ReefShelf01, SHA {s['source_sha256']}.
All7,910 original source object observations exact. Separate CrownLOD source unchanged.
Highest stone vertex-0.6877m, maximum exposed height0.2775m;38m central strip and
expanded34x31m turning ellipse clear. New stones are non-colliding peripheral dressing.
Read reef-shelf-v001/AUTHORING.md and source/native-placement proofs.
Map SHA {s['map_sha256']}; save21952/fresh24236 verified and closed.
BuiltData148e438f... unchanged; new material saved, shaders compiled, no C++/BP changes.
Matched close, broad, bowl views and3/21/40 of42 moving frames inspected. Lossless
13.407s animation retains native pixels/timings. Sparse rounded shelf remains a working
pass; reflection band and foliage card edges remain OPEN. No user/final AAA approval.

Both launchers select **{p['archive']}**, prior LookIntegration archive preserved.
Full source/cook/archive verification and normal packaged startup pass. Three camera
pairs/600-frame CSVs: {timing}.1600x900 D3D11/SM5 RTX3070 mono;
no comparative timing, played arrival or90Hz headset claim.
{keep['asset_and_config_files_exact']} prior asset/config/source hashes and seven unrelated edits exact.
All GPU owners/listeners closed. Evidence:{len(e['entries'])} raw entries,{len(e['images'])} images,
{sum(x['actual_viewed'] for x in e['images'])} actually inspected. Full goal stays ACTIVE.

'''
next_action='''**Exact next action:** continue the integrated trees/beach/water art pass from ReefShelf01.
Start with the current packaged broad lagoon and bowl-waterline views, the prior canopy
view and the exact references. Keep the124 submerged stones as a first shelf layer;
do not call it a finished rocky seabed. The larger visual gaps are the water reflection
band, unnaturally uniform shelf texture and leaf-card shading at normal play distances.
Choose a substantial, reference-led improvement with matched native and moving views.
Preserve approved cliffs, tree shapes/placements, beach grass mapping, compact arch,
taxi depth, open central water, home and controls. Read failed water trials before
trying a new diagnosis; extent/noise/no-parallax/global recapture/live-planar failed.
Do not return to bulky original trees or repeat tiny pigment/grass-gain cycles.
Follow retained art with fresh save/reopen and package checks. Final acceptance still
requires ordinary takeoff, approximately one-minute flight, offshore landing, arch taxi
and jetty arrival in the current package, suitable headset timing and user visual review.

'''
for name,end in [('GAME-STATE.md','**Parent AAA-10'),('NEW-ISLAND-PROMPT.md','Follow AAA-01')]:
 f=R/'docs/goals'/name;text=f.read_text()
 if '**Current AAA-26 /' in text:
  a=text.index('**Current AAA-26 /');b=text.index('**Previous AAA-25 /',a);text=text[:a]+block+text[b:]
 else:
  assert text.count('**Current AAA-25 /')==1;text=text.replace('**Current AAA-25 /','**Previous AAA-25 /',1);a=text.index('**Previous AAA-25 /');text=text[:a]+block+text[a:]
 a=text.index('**Exact next action:**');b=text.index(end,a);text=text[:a]+next_action+text[b:]
 text=text.replace('current LookIntegration01 has589 actors','current ReefShelf01 has593 actors')
 a=text.index('**Previous AAA-25 /');b=text.index('**Previous AAA-24 /',a);text=text[:a]+text[a:b].replace('Both launchers select **','Former AAA-25 launcher selection: **')+text[b:];f.write_text(text)
(A/'README.md').write_text(f'''# ReefShelf01 — limestone beneath the lagoon

The clear shallows now reveal irregular stone groups, with open sand between them.
A cooler limestone material keeps the stones within the water's palette. The accepted
cliffs, trees, beach and jetty remain intact. This is another working art pass; the full
AAA environment goal remains active.

![Packaged shallow shelf](packaged-reef_close.png)

[Before](reef-before-close-1-reef_close.png) · [Matched revised view](reef-cool-close-1-reef_close.png)
· [Actual moving camera](shelf-motion.webp)

![Packaged lagoon and beach](packaged-reef_broad.png)

[Waterline view](packaged-bowl_waterline.png)

124 stones are partly embedded in the measured seabed, outside the central taxi and
turning areas. Four instanced groups add20,832 triangles before culling. Highest vertex
is0.688m below water, with at most0.278m exposed above the seabed. Existing terrain and
water collision remain unchanged; the stones are non-colliding peripheral dressing.
All589 previous observed actors are exact;593 now.1,162 plants and recent shore detail
are retained. Native shaders compile and fresh reopen verifies all placements/materials.

The first warm-white stone treatment was rejected. The retained shelf is still sparse
and rounded compared with the references. The reflection band and foliage card edges
remain open.42 actual moving frames are preserved;3 named samples were inspected.

Both launchers select `{p['archive']}`. The prior working archive remains available.
Full source/cook/archive and normal startup checks pass. Three600-frame GPU medians:
{timing}. These are1600x900 D3D11/SM5 RTX3070 mono observations, not before/after
comparisons, played-arrival evidence or90Hz headset acceptance.
''')
print('ReefShelf01 state, resume prompt and packaged review updated')
