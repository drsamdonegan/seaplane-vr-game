# Adaptive limestone ledges

The previous V3/V4 normal comparison established that smoother interpolation removes
some hard triangular shading but rounds the rock and leaves uneven ledge edges. The
saved numerical diagnostic identified relief under-sampling between mesh vertices.
V5 tests conforming adaptive refinement on the same two sections, using the original
canonical c26 source. V3's depth field and 42-degree crease policy stay unchanged.

Edges whose quarter/mid/three-quarter samples deviate more than 2 cm from the prescribed
surface are split, for at most three rounds and an 80,000 added-vertex cap per mesh.
Both adjacent faces use the same inserted vertex. New points sample the same field;
UVs interpolate within the original face, and each child inherits its material role.
These are prototype resolution/allocation parameters, not final acceptance thresholds.
The three-round result still has some samples over 2 cm; the recorded maximum is
4.85 cm in sector 04 and 8.40 cm in sector 05. It is not a full surface error bound.

All original V3 vertices remain exact. Cap perimeters are unchanged and unsplit.
Other sixteen terrain meshes, every plant and all 840 transforms are preserved.
The source checks closed, consistently wound solids with positive volume, positive
child area in the original face, and UV continuity. Existing UV seams are subdivided
into more edges; no new seam locations are introduced. Raw seam-edge counts therefore
increase, which is distinct from adding a new discontinuity.

The trial adds 61,799 vertices / 123,598 triangles across sectors 04/05. Added detail
must visibly improve the same native detail/flank/wide views and justify its measured
cost before retention. Finite crossing, root-support and contact checks do not replace
art review. Curved shared closures and continuous whole-wall propagation remain open.
