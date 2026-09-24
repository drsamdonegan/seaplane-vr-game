# Matching closure for adjacent curved cliff sections

This saved/reopened Blender study supplies the internal closure needed before removing
the unchanged edge strips from the V10 connected cliff pilot. It is not a visible art
rollout. Canonical V35/c26 and the current review package remain unchanged.

The stable source arrays show sector04 column144 and sector05 column0 have the same234
perimeter vertices but different triangulations. Their curved XY span is3.896 degrees.
Sparse edge samples differ from the continuous composition warp by up to0.346m on one
triangulation and5.673m on the other; this diagnoses chordal geometry, not a visible gap
measurement. Matching perimeter vertices alone does not establish matching cap surfaces.

The first attempted direct composition mapping failed before mutation: maximum sampled
chord error5.672699m versus the proposed0.025m criterion. Long authored boundary edges
cannot remain straight and exactly follow the nonlinear composition simultaneously.
The controller archive preserves that code/config/error. The failure was not retried
unchanged or reclassified as a pass.

The saved candidate instead uses one constrained triangulation in the stable radial-height
chart, with3979 interior points per side. A cotangent harmonic solve fills the exact existing
boundary. Both meshes use the same8190 cap faces with opposite winding. All original
vertices and all exterior face indices, UVs and material roles stay exact. All822 plants,
840 poses and838 unchanged object signatures survive save/reopen. Two changed meshes
contain37909 vertices/75814 triangles each and are closed, consistently wound, positive
volume solids. Minimum projected double area is0.023603m², with no reversed projected
triangles. Solver residuals are below1e-8 before float32 quantization.

The fill differs from the unconstrained composition warp by up to6.647073m at the sampled
locations. That is reported explicitly; this candidate does not pass the failed warp-error
criterion and does not claim to be the unique or exact mathematical warped surface.
It provides matching internal faces within the fixed authored perimeter. No normal/shading
or native visual acceptance is established. The closure is deliberately a separate source
prerequisite, not a replacement for the exterior cliff art.

Finite within-mesh BVH screening found zero nonadjacent overlap candidates involving
the new caps after excluding shared-vertex neighbours. Consequently zero proper crossings
were tested/found; this is not a global intersection theorem. All8190 paired face normals
point oppositely. Original finite-screen limitations remain explicit.

## Next integration

1. Start a versioned two-section relief source from c26 using V10's field. Remove the
   fade only at the common04/05 boundary; preserve the two external pilot edges.
2. Use the same continuous field/evaluator on both copies of each shared boundary point.
   During adaptive wall refinement, split common perimeter edges identically and propagate
   those splits into the old cap faces. Exclude old cap interior diagonals from wall-field
   refinement; they are not exposed rock surfaces.
3. Recover the revised stable radial-height boundary chart from the deformation evaluator,
   then rebuild both caps once with this matched constrained-fill method. Never project
   the already-composed XY geometry onto a guessed constant world angle.
4. Verify exact paired vertices/edges/opposite faces, exterior winding/UV continuity,
   roots, routes and finite crossings; save/reopen/export. The source proof here does not
   substitute for those checks on the deformed candidate.
5. Import and judge the joined exterior with the same detail/flank/wide cameras and moving
   samples after the pending package startup is resolved. Inspect shading at the join;
   unchanged exterior geometry alone does not prove unchanged generated normals.

Full-wall propagation also needs a common field over the entire wall and consistent
adjacent boundaries. Do not extrapolate this two-section internal proof to that full scope.
