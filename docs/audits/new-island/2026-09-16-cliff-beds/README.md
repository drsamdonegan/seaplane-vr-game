# Cliff beds: stronger depth, unresolved edge tessellation

Two new trials preserve the full approved island scene. V3 gives the wall deeper,
more readable limestone beds, but sharp triangular teeth remain along the ledges.
V4 uses the exact same geometry with smooth revised interior normals. It softens the
teeth while rounding the stone, so it is not a complete correction. Neither trial is
retained in the production map. Canonical terrain V35 and canopy c26 remain unchanged.

| Canonical V35 | V3: deeper beds, selective creases | V4: same shape, smooth interior |
|---|---|---|
| ![Before](baseline-detail.png) | ![Creased](creased-detail.png) | ![Smooth](smooth-detail.png) |
| ![Before flank](baseline-flank.png) | ![Creased flank](creased-flank.png) | ![Smooth flank](smooth-flank.png) |
| ![Before wide](baseline-wide.png) | ![Creased wide](creased-wide.png) | ![Smooth wide](smooth-wide.png) |

These are nine actual Unreal captures, all inspected. Camera definitions, scene
materials and lights are unchanged; water animation differs. References re-viewed:
compact photo 6 and original photo 2. Their fractured ledges and irregular planar
faces remain the target, rather than either smooth plaster or serrated shelves.

## What the controlled comparison establishes

The imported V3 and V4 meshes have identical oriented positions, triangle counts and
material UVs. Exactly 27,299 triangle-corner normals change, all in rock sections.
V4 therefore isolates a shading change on the same physical shape. Smooth shading
reduces the hard teeth but does not produce the desired weathered fracture edges.

A read-only diagnostic compares linear edge midpoints with the prescribed relief
field. Of 93,209 revised inner edges, 4,569 deviate over 10 cm and 488 over 25 cm;
the maximum is 0.62841 m. The same evaluator reproduces all 31,409 authored changed
vertices within 7.85 micrometres. This identifies under-resolved relief between
vertices, not a global error bound or a claim that tessellation explains every defect.

## Checks and preservation

Both complete 840-object sources saved and reopened through Blender MCP. Each changes
only sectors 04/05, with 31,409 moved vertices and maximum displacement 2.53550 m.
All 822 plants, 840 poses, 9,269 shared positions, every Z coordinate and terrain
below 3 m remain exact. Both meshes stay closed with positive volume; finite crossing
checks report none. Roots pass. V4 positions/topology/material roles equal V3 exactly.

Each native preview passes source/native geometry checks, 48 source contact traces,
seven route sweeps, all 822 root checks, jetty checks and protected-home checks
(529 actors / 1,697 packages). Each world differs only by its two mesh references.
Six unbound packages per trial are retained for reproducibility. Full canonical
world/map restoration and clean editor shutdown are required by checkpoint.py.

No motion, performance, full journey, headset, playable-package or user acceptance
is claimed for these trials. The wider environment remains unfinished.

## Next art action

Continue AAA-03 from original V35/c26 with V3 bedding as a depth study. Prototype conforming adaptive edge refinement or bedding-aligned tessellation on the same two sections, driven by the saved midpoint-error diagnostics; retain finite ledge thickness and planar fracture faces. Keep all unchanged cap perimeters and original plants/shore exact. Verify manifoldness, winding, UV continuity, finite intersections and source/native contacts after topology changes, then compare the same detail/flank/wide views and measure any retained cost. Do not repeat the V2/V3/V4 smoothing-parameter loop. Solve curved shared closures before seamless whole-wall propagation.
