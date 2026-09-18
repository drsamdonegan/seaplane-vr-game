# Ledge-tree support integration — topology008

2026-09-18. Continuing `d544bc9b9fcc75035cbf3b209cd3cc72d7056bf5`.
Previous turn: PROGRESS. Topology007 remains unchanged rollback; retained topology008
addresses T7-V1: the smooth vertical column above ledge tree456.

The original photo2, compact photo6 and actual topology007 right view were reinspected.
Exact source7 and all 822 plant signatures were checked through Blender MCP. Its
338,601 base samples identified actual support faces. A finite rectangle around tree456
replaces its former full-height exclusion; other rim support columns remain protected.

Selection: approximately197..215 degrees, requested11..60 m, constrained by the measured
2 m crest guard. The actual boundary spans10.403..42.727 m. The main region has66,840
faces with1,372 seam vertices across two simple loops (outer boundary plus support hole).
Two disconnected faces were excluded. Zero boundary crossings or reversed projected faces.
The support rectangle expands84 actual faces by1.5 m, covering chart234.065..239.645 m
and height14.015..23.635 m. The boundary follows original triangle edges.

Attempt1 passed finite geometry, but165 vertical rays for tree456 hit new overhead relief.
Maximum contact change10.398468 m. No newly exposed plant; exact-contact preservation
failed. It was rejected before save/import and archived under `attempt-1`.

Attempt2 uses the actual608 base points of tree456 to constrain new upper relief outside
its footprint. Radial floor66.702524 m includes0.18 m margin; full angular interval
204.546821..206.495553 degrees, with0.4 degree falloff. Above22.135292 m a smooth lower
bound with0.3 m softness moves3,754 points outward by at most0.520488 m. The original
support and seam vertices remain exact. All338,601 contact samples then match exactly;
zero new exposure,233 inherited exposed bases remain.

New domain79,014 faces; total1,398,143 vertices/2,796,242 triangles, adding12,174
(about0.44%). All2,717,228 outside faces preserve positions, UVs and normals. Maximum
radial change1.481061 m. Finite geometry screen:4,194,363 closed consistently wound edges,
zero detected proper crossings; shared/coplanar and unchanged-only exclusions mean no
exhaustive global proof. Direct archived CC0 cliff_side mapping and original source4
macro envelope are reused exactly; no new material, scan orientation or water changes.

All ten actual matched source clays were inspected. The upper strip now has fractured
beds joining the adjoining wall. A smaller smooth support patch, smooth crest caps,
coarse edges and broad soft faces remain. Qualified for native comparison only.

## Native review and retained result

All fourteen actual matched native images were inspected. Retain topology008 as a working
improvement; the full AAA goal remains active. Topology007 is unchanged rollback.

Panel: the tall smooth strip above the ledge tree now has broken beds joining the adjoining wall. The smaller smooth support patch around and below the tree remains. Retain this working improvement.

Detail: the new relief fills the middle and upper strip convincingly relative to the previous blank geometry. Coarse angular edges, soft large faces and rounded smooth crest caps remain. Cool shadow lighting still differs from the warm pale references.

Context: the conspicuous vertical interruption is reduced. The tree pose and base support remain exact; the pre-existing exposed-root defects are not solved by this pass.

Left/right: the new upper relief joins the surrounding fractured wall without the prior full-height smooth column. Smooth local support and upper shoulder areas remain, as do repeated scan motifs and coarse ledge lips.

Arch: entrance feet, compact enclosure and water access remain intact. The upper wall change is modest from this distance. Water animation differs between captures; its settings and materials are unchanged.

Overhead: compact lagoon, wooded rim, beach and jetty remain intact. All 822 plant signatures and the sampled support contacts are unchanged; the terrain change stays local to the selected wall.

| View | Before | After |
| --- | --- | --- |
| Support column | [panel](before-panel.png) | [panel](after-panel.png) |
| Close detail | [detail](before-detail.png) | [detail](after-detail.png) |
| Lagoon context | [context](before-context.png) | [context](after-context.png) |
| Left join | [left](before-left.png) | [left](after-left.png) |
| Right join | [right](before-right.png) | [right](after-right.png) |
| Arch arrival | [arch](before-arch.png) | [arch](after-arch.png) |
| Overhead | [overhead](before-overhead.png) | [overhead](after-overhead.png) |

Source SHA `8b7d6d4b10dd783c1dfd160f0cd9744e941930619c669abb99776e6fb737c685`, 382,117,043 bytes.
FBX SHA `2cb9d75230df79323e6b47294dd0b213f8be8c23010b61190274dedaffdc4802`, 282,108,044 bytes.
Map `/Game/SeaplaneVR/Islands/Island02/CliffTopology_V8Trial/L_Island02CliffTopology08`, SHA `a1096264415db03cbc81ad34681281f6ab35b4c3c450f0de72b2b7de67598416`, 571 actors.

All 2,796,242 native triangles and their corner positions/UVs match the source.
Maximum corner-normal error 0.389100 degrees. All 44 sampled contacts pass
(41 hit/3 clear), maximum error 0.000382280 cm.
All 19 depth samples/7 static route sweeps pass.
These establish sampled static geometry correspondence, not played arrival or runtime cost.


The full world was saved/reopened, then a fresh saved-map handle opened and actual
[detail](saved-detail.png) and [overhead](saved-overhead.png) reviewed in the same editor
process. Six owned packages: mesh, four unused importer materials and map. Only terrain
mesh binding changes. All 822 plants, water/materials, compact lagoon, jetty and arch remain.
Blender5820 restored C26/closed before Unreal356. All native handles closed, canonical
world restored, editor closed; terminal receipt and empty owner/listener inventory verified.
Any shutdown transport ReadError is resolved by that terminal evidence, not a repeated call.
Protected prior files/selectors and seven unrelated edits remain exact. Heavy folders
are D-backed; no storage relocation in this pass.

## Limitations and next action

Engine CustomDepthWorldUnits buffer/debug visualization shader still fails compilation before and after import (PCD3D_SM5/FDebugViewModePS X8000). Actual textured views inspected; clean packaged shader validation remains open. See shader-warning-review.json and archived editor log.

- T7-V1: Full-height support column replaced by fractured upper wall. Smaller smooth support patch and cap remain; actual tree support is preserved.
- T4-V2: Coarse stepped edges, broad soft faces and repeated scan motifs remain visible close up. Diagnose actual surface triangles and bedding breaks before the next geometry edit.
- T8-V1: Smooth rounded upper caps and shoulders still interrupt the fractured inner wall. Refine with measured crest/root clearance, not unbounded displacement.
- N70-V3: 233 inherited exposed plant bases remain; all 822 plant signatures and 338601 contact samples preserved with zero new exposure.
- N70-V5: Outer cliff, beach/jetty/camp, lighting, moving review, measured runtime cost and current packaged delivery remain pending.
- T7-S1: Engine CustomDepthWorldUnits debug shader still fails compilation in baseline and candidate captures; clean runtime/package shader validation remains open.

Resume topology008/CliffTopology08. Diagnose T4-V2 close stepped edges against the actual detail view and reference photo2/compact6; inspect surface triangle directions and bedding breaks, then author a coherent local geometric refinement. Preserve the new upper-strip integration, actual root support, shore feet, compact arch/lagoon, jetty and all 822 plants. Do not weaken the 8-degree normal gate or repeat noisy displacement/blanket smoothing/subdivision of the old folded field. Smooth upper caps, inherited roots, outer cliff and the wider art/motion/performance/package queue remain open.

Classification: PROGRESS. No cold restart, moving visual review, measured performance,
headset budget, played flight/taxi, current-package or user visual approval claim.
Public launchers still select `lagoon-ripples1-1`. Full NI-AAA remains active.
