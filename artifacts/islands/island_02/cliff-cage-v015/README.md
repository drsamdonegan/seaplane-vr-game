# Weathered fractured cells — preserved failed projected-winding check

Adds shared edge polylines (up to 0.08994 m offsets) to Cage14's primary cells.
Both adjacent star kernels constrain every weathered edge; three edges required
smaller offsets. Each cell front is split along a real intersection of two planes.
No arbitrary shading normals or disconnected rock cladding are used.

22,149 vertices / 43,873 triangles. Chart topology is an oriented disk with 423
external edges. Builder checks positive chart area and float32 3D area, with minimum
6.19341e-6 m2. Both actual clay images show more broken edges and surface relief,
but the wide surface is still stylized and the perimeter is an unfitted rectangle.

**Rejected geometry:** independent saved-object readback reached the projected
winding guard and failed on five front triangles. The same five are inverted in
double precision, so serialization is not the cause. Ear clipping selected diagonals
valid in chart space that fall outside the physical Y/Z polygon at macro mapping
breakpoints. All vertices/indices had matched before this guard failed. The canonical
scene was reopened by the verification's `finally` block.

The failed readback and full five-face double/float32 diagnosis are archived in the
[connected-cell audit](../../../../docs/audits/new-island/2026-09-16-connected-rock-cells/README.md).
Do not import or integrate this version. Cage16 preserves the shape and selects
triangulation ears valid in both chart and physical projected space, retaining the
original guards. This version remains untouched as failure evidence.
