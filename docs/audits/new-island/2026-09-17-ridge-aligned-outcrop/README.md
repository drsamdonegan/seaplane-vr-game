# Ridge-aligned outcrop and shading diagnosis — 2026-09-17

Cage28 is a useful **local authoring foundation**, not a finished AAA cliff or a
production promotion. The new topology follows the edges of one angular outcrop,
removing the sawtooth triangles and rounded underside seen in previous trials.
All 822 approved plants remain exact; the requested bulky-tree replacement is complete.

## Actual visual evidence

Fifteen images were opened and reviewed: five unsaved diagnostic clays, the saved28
clay, eight fresh native before/after views, and one separate previous26 native detail.
Fresh native before is canonical massingV35/canopyV26. The immediate source parent is
cliff-cage-v026; these baselines must not be confused. Source diagnostics use one camera;
saved28 uses that camera but a different sample count. Native pairs use matched cameras.

| Evidence | Observation |
|---|---|
| [Flat](diagnostic-flat.png), [automatic](diagnostic-automatic.png), [weighted](diagnostic-weighted.png) | Smoothing reduces facets but leaves an oval bulge. Weighted normals also change normals outside the patch. |
| [Old topology/angular profile](diagnostic-prismatic.png), [ridge-aligned topology](diagnostic-ridge-cut.png), [saved28](saved28-focus-clay.png) | Angular profile alone produces sawteeth; explicit ridge cuts produce clean planes. |
| [Fresh focus before](before-native-focus.png), [after](after-native-focus.png) | Clean selected ledge, but surrounding large smooth faces and etched joints remain artificial. |
| [Previous26 detail](previous26-native-detail.png), [current detail](after-native-detail.png) | Selected ledge is less rounded/faceted. Other outcrops and pilot perimeter remain unfinished. |
| [Fresh wide before](before-native-wide.png), [after](after-native-wide.png) | The local left-wall pilot is only part of the unfinished lagoon environment. |
| [Fresh join before](before-native-join.png), [after](after-native-join.png) | No visible open boundary crack, but a conspicuous transition to untreated rock remains. |

## Reproducible source and bounded checks

Source `artifacts/islands/island_02/cliff-cage-v028/DriftwoodCove_CliffCage.blend`
SHA256 `9c30cf3616ed4c9e400b8947397abdfdd45936e30b5aedba7d8a8971be5512cc`.
Exact immediate parent26 SHA256
`39f9894e0bce9c7092899cc31441bdfa5ed5644b036bcc9af09479b6bb525ce5`.
Only sector04 differs from immediate parent. Sector05 geometry/shading/NPZ are exact26.
Both differ from the canonical source. Initial scope metadata confused those baselines;
the failed check and metadata correction are retained. No source or guard was changed
to resolve that metadata error.

The selected outcrop is ledge3 from26 (z21.2m, chartu[-7,.3], amplitude.35m,
width.95m,dip.024). Fourteen affine profile-ridge cuts align the topology. Only newly
inserted linked near-corners are welded, within60um reference/20um render and200 limit;
original vertices are never welded. Sector04 has172230 vertices/343942 triangles,
an increase of3122/6244. Sector05 remains156433/312348. Minimum triangle areas are
1.033397e-9m2 and3.6466995e-10m2; closed meshes, shared7853capfaces/605edges preserved.
All840 poses,822 plants and839 other objects are exact immediate parent. Canonical
other-object count is838. Root, exterior/UV, geometric-normal and finite geometry
checks pass. The intersection screen tests proper crossings, excluding adjacent and
coplanar cases; zero nonadjacent candidate pairs were tested, so this is not global proof.

Export retains nonmutating FBX unit conversion; source SHA remains exact. Native
coordinates match exported expectations exactly. All530084 explicit flat faces /
1590252 corners match saved source normals; maximum0.383916deg under the existing1deg
native guard. Source geometric-normal guard remains0.1deg (maximum0.070404deg).
Native CHECK passes54 contacts (47distributed plus7focused front/top/underside), max
error0.001702cm; all7route sweeps clear; all822 plants/roots and529homeactors/
1697homepackages preserved. Jetty16static contacts and shore connection pass.
This editor check does not establish floating motion, played arrival or VR performance.

## Diagnostic limits and failures

Original27 encoding error reproduced:0.404995deg curved,0.676204deg all and37
setter-changed sharp edges. Local packed-normal clearing **plus** isolated fan boundaries
reduced maximum encoding error to0.038520deg. Two factors changed; neither alone is
proved causal. Weighted normals changed outside normals by50.457deg, so that modifier
is not retained as a scoped method. Its default merge_customdata=True first changed UVs;
retryFalse preserved them. The initial ridge-cut attempt had zero-area inserted corners;
bounded insertion-only welding resolved them. Failure files remain evidence, not current
success reports. Historical setup.changed_edge_flags=10782 counts considered edges,
not actual flips; the corrected helper separates those quantities.

## Disposition and next action

Retain28 as the source foundation for the next **small** extension of ridge-aligned,
varied rock planes and fractured ends. Compare early in Unreal. Avoid another
shading-only rollout, continuous ledge rails, regular masonry, or a broad cell redesign.
The other18 fragments, broad smooth faces, etched joints and obvious pilot perimeter
remain open. Whole-island cohesion, shoreline/water, jetty detail, moving/performance
review and verified playable delivery remain NI-AAA work.

Native trial changes are temporary. The checkpoint manifest records exact restoration,
six archived/removed trial packages, protected files and final engine ownership.
The existing package's strict check stands; foreground startup readiness remains
unanswered and no blind launch retry or launcher change was made.
Full NI-AAA remains **ACTIVE**. No final user visual approval is inferred.
