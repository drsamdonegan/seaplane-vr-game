# Resolved ledge edges, unresolved masonry pattern

V5 demonstrates that conforming mesh refinement removes most of the prominent
triangular teeth in the previous ledges. V6 then makes those ledges less straight
and uniform. Both still read as stacked masonry, so neither is retained in the
production map. Canonical V35 terrain and the complete c26 approved canopy remain.

| Canonical V35 (fresh V6 baseline) | V5 adaptive edges | V6 weathered bedding |
|---|---|---|
| ![Before](v6-before-detail.png) | ![V5](v5-after-detail.png) | ![V6](v6-after-detail.png) |
| ![Before flank](v6-before-flank.png) | ![V5 flank](v5-after-flank.png) | ![V6 flank](v6-after-flank.png) |
| ![Before wide](v6-before-wide.png) | ![V5 wide](v5-after-wide.png) | ![V6 wide](v6-after-wide.png) |

All twelve captures, including each trial's own three fresh baseline images, were
inspected. The camera definitions match exactly; materials and lighting are fixed.
Water animation varies. Compact reference photo6 and the prior V3 close view were
also inspected. Saved camera definitions and hashes are in visual-review.json.

## What changed and what it establishes

V5 uses the exact original V3 vertices, relief field and 42-degree crease rule. It
adds 61,799 vertices /123,598 triangles through conforming edge bisection. Sampled
edge error falls from a maximum0.62841m to0.08397m. Better edges reveal the long,
rectangular slab pattern as the next dominant defect. This was hidden by jagged
sampling in the earlier mesh; changing normals alone did not resolve it.

V6 retains that refinement method while varying layer thickness, fragment length,
bedding, joints and edge chips. It adds110,412vertices /220,824triangles, for356,536
triangles across the two meshes. Final maximum sampled error is0.088946m. The field
is still assembled from rectangular slab cells; the visible block grid persists
even with uneven boundaries. A different geological structure is needed, rather
than another noise-amplitude or normal-smoothing pass.

The threshold used to select edge splits was2cm, with three bounded rounds and an
80,000-added-vertex cap per mesh. Some final samples exceed2cm; neither trial passes
a2cm global accuracy bound. The extra triangles are not performance-qualified.

## Checks and preserved scene

Both complete840-object Blender sources saved and reopened. Only sectors04/05
change. All822approved plants, all840poses,9269shared-position comparisons, cap
perimeters, originalZ and low shore remain exact. Both solids have consistent
winding and positive volume. UV interpolation introduces no new seam locations;
existing seam edges subdivide. Root checks pass. Finite crossing checks detect no
nonadjacent intersections, with the exclusions recorded in their reports.

Each Unreal trial passes exact source/native geometry and role checks,47source
contact rays,7route sweeps,822plant roots,jetty and protected home checks
(529actors/1697packages). Only two mesh references differ in each preview. Six
saved but unbound trial packages per version are kept for reproduction. Archive
checkpoint requires full world/map restoration, unchanged previous package bytes
and clean editor shutdown. No new playable package is produced.

## Next action

Continue AAA-03 from canonical V35/c26 with the proven stable chart and conforming refinement. Replace the field made from a minimum of rectangular slab cells; do not run another normal-smoothing or cell-noise parameter variation. Prototype a few larger fractured rock masses with discontinuous bedding and selective joints, leaving connected rock between ledges rather than making every course a full-width dark groove. Compare the same native close/flank/wide views to compact reference6 and original2 before wider propagation. Preserve exact plants, cap perimeters and low shore during this pilot; verify closed winding/UV continuity/finite intersections/roots and exported native contacts. Once a surface is visually worth retaining, measure the added geometry cost and inspect motion, then solve curved shared closures and eliminate the boundary fades before whole-wall rollout.

Full NI-AAA remains active. These checks do not constitute final art, moving, gameplay, performance, headset or user acceptance.
