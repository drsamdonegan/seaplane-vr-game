# Tree bases: procedural source repair

231 plants have a saved root adjustment that removes the broad, floating foot of the
trunk. Upper trees, placements and accepted cliffs are preserved. This is a Blender
source revision; **the current Unreal map is still LagoonLight01**. Native review,
LOD/culling checks, cost and playable delivery remain pending. NI-AAA stays active.

| Location | Before | Retained smooth repair |
|---|---|---|
| Sloped base, tree 0 | [Before](smooth-before-0000.png) | [After](smooth-after-0000.png) |
| Steep ledge, tree 131 | [Before](before-0131.png) | [After](smooth-after-0131.png) |
| Cliff edge, tree 329 | [Before](smooth-before-0329.png) | [After](smooth-after-0329.png) |
| Saved procedural source, tree 131 | | [Reopened source render](saved-procedural-0131.png) |

These are actual matched Blender clay renders, inspected individually. They demonstrate
contact and shape, not Unreal material or canopy quality. The
[rejected radial projection](after-0131.png) folded the roots and was discarded.

The earlier highest-downward-ray report overstated some gaps around overhangs. Local
surface measurements and volume-intersection checks identify 231 roots needing adjustment.
The retained smooth mapping narrows the lowest base where needed and extends it into the
terrain, fading to zero above 0.65 m in each source mesh's local space. The entire tree is
not moved. Existing placement scales still apply.

All 137,528 samples on changed bases pass the terrain-volume check. No new collapsed
triangles were found in affected root faces. The 591 unchanged plants retain the existing
2 cm exposure tolerance; four sparse parity checks found exposed points there, all below
that tolerance. This does not claim every unchanged point is buried. The older 233-root
report remains historical evidence.

The source retains original mesh data and poses. A shared Geometry Nodes group stores
each adjustment without duplicating crowns. Five evaluated examples match the formula
within 0.000000060 m for position and 0.000000137 for normal vectors. Upper positions are
exact. Reopen verifies all 231 parameters. Render modifiers are enabled; viewport modifiers
default off to avoid expanding hundreds of shared meshes at once. Enable one isolated
tree's modifier for source review.

Every source plant maps uniquely to the existing 822 Unreal instances in 21 groups: zero
position error and at most 0.000001030 basis error. This prepares integration; it does not
modify the runtime. The source session closed cleanly after restoring its parent, with no
remaining editor/process listener. Previous native assets and unrelated work are unchanged.

Next: implement and review the equivalent deformation in Unreal while retaining instancing
and LODs. Inspect material graphs, custom data, normals, collision and shadow/culling bounds.
Then review native close contacts and canopy motion, measure cost, save/reopen, and continue
ground and beach dressing.
