# Irregular fracture cells — source study, still visibly tiled

Builds 830 connected anisotropic Voronoi rock cells from the same bed distribution.
Incident-site identities determine shared vertices; each local clipping result is
checked against all sites. Correlated bed depth replaces Cage13's large independent
cell offsets. Faces remain physical planes, connected through narrow weathered rims.

7,344 vertices / 14,556 triangles; disk Euler characteristic 1. Independent saved
object readback matches float32 positions/indices, with consistent projected
orientation and minimum area 2.99861e-5 m2. No zero-area faces. The report's legacy
`maximum_shared_coordinate_error_m` label refers to normalized Voronoi coordinates,
not metres; observed normalized residual is 4.32571e-14.

Both actual close/wide clay images were inspected. The rectangular brick pattern
is reduced, but the surface resembles flat polygonal tiles. Cage15 adds shared
irregular edge polylines and explicitly intersected fracture planes within each cell.

Use only the direct `preview.py:run(view, 'control')` mode through Blender MCP.
`IrregularBedControl.blend` contains one open unfitted disk. These are source shape
studies with the two old sectors hidden, not full source or native acceptance.
