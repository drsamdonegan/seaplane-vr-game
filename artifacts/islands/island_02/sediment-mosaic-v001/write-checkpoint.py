from pathlib import Path
import json
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;A=R/'docs/audits/new-island/2026-09-20-sediment-mosaic';runtime=R/'gates/journey-package/runtime-sediment-mosaic-review-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
s=read(H/'saved-manifest.json');p=read(H/'package-reverified.json');e=read(A/'evidence-manifest.json');v=read(A/'preservation.json');m=read(runtime/'metrics.json');owners=read(H/'owners-closed.json')
assert not owners['owners'] and not owners['listeners']
assert s['result']=='SEDIMENT_MOSAIC_FRESH_EDITOR_VERIFIED' and p['result']=='CURRENT_ARCHIVE_SOURCE_COOK_REVERIFIED'
assert read(runtime/'startup-contract.json')['result']=='PASS'
assert read(H/'package-images-viewed.json')['views']==['stone_close','reef_broad','beach_detail']
timing={r['view']['name']:r['statistics']['GPUTime']['median'] for r in m['views']}
block=f'''**Current AAA-37 / Sediment03, from verified c3efb8eb.**
AAA-36 PROGRESS; this pass retained art PROGRESS. NI-AAA ACTIVE.
[Native and packaged review](../audits/new-island/2026-09-20-sediment-mosaic/README.md).
Smaller irregular gravel deposits and fine sand replace the coarse uniform seabed mix.
Sediment01 rejected as too sandy; Sediment02 superseded to restore original shallow fade in Sediment03.
Only two copied weight nodes and three terrain material overrides change across 593 actors.
All 1,162 plants, 599 stones, geometry/collision, water, cliff/jetty/home and gameplay exact.
Six matched original/final close/beach/broad images inspected. Motion3 has 43 frames;
only 3/21/40 viewed. Jagged rock-base join remains; no seam fix or whole-motion approval.

Stage sediment-mosaic-v001; native SedimentMosaic_V1Trial; read AUTHORING.md.
Author 16804 / fresh 24624 verify/save/reopen/close. Map {s['map_sha256']}.
BuiltData 148e438f... and WeatheredStones source/tree derivatives exact. Twelve copied
assets retained; only four Sediment03 assets bound. Originals and rejected trials preserved.
Internal Pattern03 selection key means NEW Sediment03 mapping in prepared3.json.
Current source/cook/archive/startup checks pass; both launchers select
**D:/SeaplaneVR-Builds/new-island-sediment-mosaic-1/archive/Windows**.
Package SHA {p['package_sha256']}; previous WeatheredStones archive retained.
Packaged 600-frame mono GPU medians: stone_close {timing['stone_close']:.4f} ms,
reef_broad {timing['reef_broad']:.4f} ms, beach_detail {timing['beach_detail']:.4f} ms.
Three packaged images inspected. No controlled A/B timing, played or stereo approval.
Prior close-foliage 12.1262 ms remains unresolved; desktop timings are not 90 Hz headset proof.
{v['protected_files']} protected file hashes and seven unrelated edits exact. No live GPU owners/listeners.
{len(e['raw_entries'])} raw evidence files and{len(e['viewed_images'])} actually inspected images retained.
Scoped checkpoint verification: gates/mcp/aaa37-sediment-mosaic-checkpoint/checkpoint-head-verified.json.

**Next:** return to current foliage readability and cost. Fresh close/canopy/waterline
views plus finite native camera motion should identify whether remaining fine twig/leaf
artifacts come from alpha coverage, LOD switching or geometry; make one bounded correction
from evidence and measure it. Preserve accepted canopy coverage and current Sediment03,
WeatheredStones, ShelfFairing, cliffs, jetty, original water and home. Do not redo bulky-tree
replacement or twig cleanup, or repeat AAA-35 water controls. Low shore join, arch reflection,
close foliage cost and integrated played/user visual review remain open. NI-AAA not complete.

'''
f=R/'docs/goals/GAME-STATE.md';t=f.read_text();a=t.index('**Current AAA-37');b=t.index('**Previous AAA-36',a);f.write_text(t[:a]+block+t[b:])
f=R/'docs/goals/NEW-ISLAND-PROMPT.md';t=f.read_text();a=t.index('Current delivered checkpoint:');b=t.index('```text',a);f.write_text(t[:a]+'''Current delivered checkpoint: **AAA-37 Sediment03**, over WeatheredStones01,
TwigContinuity01, ShelfFairing01, StoneDepth01 and FoliageNormals01. Read GAME-STATE and
`artifacts/islands/island_02/sediment-mosaic-v001/AUTHORING.md`. Two copied material nodes
create smaller gravel deposits and fine sand gaps. Three terrain overrides only;
all geometry, current trees, water and accepted cliffs/jetty remain exact.
Saved/reopened map b13c0371... and new-island-sediment-mosaic-1 package are verified.
Both launchers select that archive; previous versions remain available.

Next: diagnose fine foliage readability/LOD and close cost from current native moving
views, then one bounded correction. Preserve current coverage and sediment/shore work.
Do not redo bulky-tree replacement, completed twig removal, stone rounding or rejected
AAA-35 water controls. Jagged low rock-base join, arch reflection and integrated review
remain open. Goal ACTIVE; exact ownership, evidence and queue are in GAME-STATE.

'''+t[b:])
table='\n'.join(f"| {r['view']['name']} | {r['statistics']['GPUTime']['median']:.4f} | {r['statistics']['GPUTime']['p95']:.4f} |" for r in m['views'])
f=A/'README.md';t=f.read_text();delivery=f'''Current playable build: `D:/SeaplaneVR-Builds/new-island-sediment-mosaic-1/archive/Windows`,
selected in both existing launchers after complete source/cook/archive and normal startup
verification. Prior WeatheredStones archive retained. Package SHA `{p['package_sha256']}`.

Author 16804 / fresh 24624 save/reopen checks confirm all 593 actors and the two graphs. Only
three material overrides and two custom weight nodes differ; every other graph field and
parameter is exact. All geometry and separate tree source derivatives are unchanged.
157 protected hashes and seven unrelated edits match. No GPU owners/listeners remain.

Three packaged images inspected. Each stationary camera has 600 verified CSV frames at
1600x900 D3D11/SM5, RTX3070, mono. These are observations, not controlled A/B or VR proof.

| View | Median GPU ms | P95 GPU ms |
|---|---:|---:|
{table}

![Before close](aaa37-before-close-1.png)
![After close](aaa37-after3-close-1.png)
![Current packaged lagoon](packaged-reef_broad.png)

Evidence manifest retains{len(e['raw_entries'])} raw files and{len(e['viewed_images'])} actually inspected images.
Motion1 samples 3/21/39 of 41 frames; final Motion3 samples 3/21/40 of 43 frames only.
The serial client reported session-close HTTP 202 after each successful/restored capture;
no authoring failure or repeated movement was inferred from that transport cleanup notice.

Next: fine foliage readability/LOD and close cost. Shore join and arch reflection remain;
this material revision does not complete the environment goal or establish user approval.
''';assert 'Current package verification is pending.' in t;f.write_text(t.replace('Current package verification is pending.',delivery))
print('Checkpoint documents updated from verified receipts')
