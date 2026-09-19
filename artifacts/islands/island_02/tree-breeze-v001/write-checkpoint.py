from pathlib import Path
import json
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;A=R/'docs/audits/new-island/2026-09-20-tree-breeze'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
s=read(H/'saved-manifest.json');p=read(H/'package-reverified.json');e=read(A/'evidence-manifest.json');v=read(R/'gates/journey-package/runtime-tree-breeze-review-1/metrics.json');assert read(A/'preservation.json')['result']=='TREE_BREEZE_PRESERVATION_VERIFIED'
metrics={x['view']['name']:x['statistics']['GPUTime']['median'] for x in v['views']}
block=f'''**Current AAA-39 / TreeBreeze02, from verified b8096a8a.**
Retained art PROGRESS; NI-AAA ACTIVE.
[Native and packaged review](../audits/new-island/2026-09-20-tree-breeze/README.md).
Gentle coherent motion now covers all21 destination canopy groups/1162plants.
22 copied materials change81overrides only; full leaves, geometry, placement, root
custom data, collision, cliffs/jetty/home and original water remain unchanged.
Roots through local65cm stay fixed; square height weight increases crown movement.
Uniform wave expressions replace costly vertex trig; added world displacement
<=9.487cm, declared10cm, no vertical movement. Original root-contact WPO preserved.
Smaller plants naturally move less under the common source-height weighting.

Native ABAB600frames/phase: first36tree pilot+.2222/.1739ms; uniform pilot
+.1197/.0374ms; full-canopy+.32965/.2811ms GPU,827original/824breeze draw medians.
These are desktop editor comparisons, not90Hz/headset proof. Source and all original
leaf surface outputs remain exact. Close foliage cost remains open.
39frame stationary clips and42frame moving canopy clip retained; only listed samples
were viewed. No whole-clip, played or final AAA acceptance.

Saved by21988, reopened/verified by12916. Map {s['map_sha256']};
BuiltData148e438f... and WeatheredStones master/18TwigContinuity derivatives exact.
Read tree-breeze-v001/AUTHORING.md and saved-manifest.json before resuming.
All22Breeze02 materials retained;4Breeze01 controls saved but UNASSIGNED.
169 protected files and7unrelated edits exact. All GPU owners/listeners closed.
Both launchers select **D:/SeaplaneVR-Builds/new-island-tree-breeze-1/archive/Windows**.
Package SHA {p['package_sha256']}; prior Sediment03 archive retained.
Source/cook/archive and startup checks pass.600frame packaged mono GPU medians:
canopy {metrics['canopy_detail']:.4f}ms, close leaves {metrics['leaf_close']:.4f}ms,
lagoon {metrics['bowl_waterline']:.4f}ms. Three actual packaged images inspected.
{len(e['entries'])}raw evidence entries and{len(e['viewed_images'])}viewed images retained.
Scoped commit proof: gates/mcp/aaa39-tree-breeze-checkpoint/checkpoint-head-verified.json.

**Next:** continue beach/water integration. Fresh close beach/shore/arch views against
the references should locate the remaining jagged rock-base/sand join. Test a bounded
shore-contact dressing or material transition while preserving accepted cliff geometry
AND materials, current wind, Sediment03, rounded stones, water depth and route clearance.
Arch reflection remains unresolved; revisit only with a distinct evidence-backed cause,
not the rejected AAA35depth/mip/normal/specular/fog controls. Keep exact latest source,
map/package and ownership in this block. Do not repeat bulky trees, twig pruning,
leaf-collapse/extraLOD pilots or wind setup. Integrated user/played review remains open.

'''
file=R/'docs/goals/GAME-STATE.md';t=file.read_text();a=t.index('**Current AAA-39');b=t.index('**Previous AAA-38',a);file.write_text(t[:a]+block+t[b:])
file=R/'docs/goals/NEW-ISLAND-PROMPT.md';t=file.read_text();a=t.index('Current delivered checkpoint:');b=t.index('```text',a);intro='''Current delivered checkpoint: **AAA-39 TreeBreeze02**, over Sediment03,
WeatheredStones01, TwigContinuity01, ShelfFairing01 and FoliageNormals01.
Read GAME-STATE and artifacts/islands/island_02/tree-breeze-v001/AUTHORING.md.
All1162destination plants now have subtle coherent root-anchored motion.22 copied
materials/81overrides only; full leaves, root contact, placement and collision exact.
Saved/reopened map0b8773cb... and new-island-tree-breeze-1 package verified.
Both launchers select it; prior versions remain available. All owners closed.

Next: fresh beach/shore/arch comparison and a bounded contact-dressing or material
transition trial for the jagged sand/rock-base join. Preserve accepted cliff geometry
AND materials, current trees/wind, Sediment03, water depth and navigation envelopes.
Arch reflection remains open; require a distinct supported cause before further edits.
Do not repeat AAA35water controls, bulky-tree replacement, twig pruning or AAA38leaf
collapse/extraLOD pilots. Close canopy GPU cost and integrated user/played review remain.
NI-AAA ACTIVE; exact latest evidence and queue are in GAME-STATE.

''';file.write_text(t[:a]+intro+t[b:])
summary=f'''# Tree breeze — retained working revision

All 1,162 destination plants now sway gently together through their wood and leaves.
Their roots remain fixed and the current leaf geometry is preserved. This changes
22 copied materials and81 slot overrides; accepted cliffs, beach/stone geometry, original
water, home environment and gameplay state are unchanged.

The initial per-vertex wave pilot cost+0.17–0.22 ms. The retained uniform wave version
cost+0.04–0.12 ms for 36 trees and+0.28–0.33 ms across the full canopy in matched 600-frame ABAB
desktop-editor measurements. This is an art tradeoff, not a 90 Hz headset performance pass.
Analytic added displacement is below 9.487 cm and the declared bound is 10 cm. Existing
root-contact offsets and full leaf colour/normal/alpha/AO/subsurface outputs are preserved.

Fresh editor 12916 verified saves from 21988. Normal startup state, complete source/cook/
archive verification, and three packaged camera captures pass. Both launchers select
`D:/SeaplaneVR-Builds/new-island-tree-breeze-1/archive/Windows`.

| Packaged view | GPU median (600 frames, mono 1600x900) |
|---|---:|
| Canopy | {metrics['canopy_detail']:.4f}ms |
| Close foliage | {metrics['leaf_close']:.4f}ms |
| Lagoon | {metrics['bowl_waterline']:.4f}ms |

![Current canopy](packaged-canopy_detail.png)
![Current lagoon](packaged-bowl_waterline.png)

Stationary and moving camera sequences are in raw-evidence.zip. The evidence manifest
lists the exact sampled frames actually viewed; whole-clip/played/stereo approval is
not claimed. The original 4 Breeze01 controls remain saved and unassigned.
Native authoring hit one incorrect Sine pin name; the inspected unreferenced copy was
reset and successfully rebuilt with the native empty pin. Original assets were preserved.
The raw SAVE receipt inherited stale preceding-stage metadata; the fresh manifest filters
it. Scope proof of 81 bindings/22 materials is authoritative.

See preservation.json, evidence-manifest.json and tree-breeze-v001/AUTHORING.md.
Map `{s['map_sha256']}`; package `{p['package_sha256']}`.
169 protected files and seven unrelated edits are exact. Previous archive retained.
Next work: beach/rock contact and distinct diagnosis of the arch reflection. NI-AAA active.
''';(A/'README.md').write_text(summary)
with (H/'AUTHORING.md').open('a') as f:f.write('\n\nVerified delivered checkpoint\n'+block)
print('Updated GAME-STATE, resume prompt, authoring record and audit')
