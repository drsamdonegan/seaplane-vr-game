# Local cliff surface studies44

Parent is the saved, technically qualified source43, SHA256
`b62edd9051fdf3b68a15ebedb0caf1fb0841a586820dac3e44a273ccb2886812`.
These are temporary Blender MCP studies. No saved44 blend, FBX, native import or
production promotion exists. Source43 is reopened in each study's `finally` block.

## Fixed geometry normal comparison

Actually viewed both detail/context PNGs for35 and75 degrees, plus43's matched detail.
The two studies change only corner normals/smooth flags on355053 selected triangles.
Vertex positions, topology and UVs remain byte-exact. Fans couple across the common wall.

Both reduce small interior facets, but leave serrated ledges and fracture boundaries.
The broad smoothed faces look softer/rounded without fixing the continuous deep slots
or rectangular treatment boundary. Neither is accepted as the final surface treatment.

Pairwise edge angles do not bound the deviation of a complete smoothing fan.35 reaches
69.29/83.91 degrees from face normals on04/05;75 reaches125.06/140.42 degrees, so the75
fan can point behind some faces. Intended-to-encoded Blender errors are0.700/0.858
degrees, not qualified passes. Do not relax the0.1-degree geometric-flat guard or
promote either normal study simply because native import has a different1-degree guard.

## Local remeshing study

`local-projection-survey.py` finds positive physical(-Y,Z) disks inside saved43's safe
domain. This is a new, smaller domain, not a reversal of41's invalid broad projection.
`layer-remesh-study.py` preserves original patch boundaries and all outside triangles,
and samples a constrained grid along actual bedding shoulders. It additionally rejects
inclusive nonadjacent boundary crossings/touches/collinear overlap. A positive disk
projection is only the prerequisite; mesh/source/native acceptance still needs proof.

The study uses actual saved43 boundary coordinates and interpolated backing positions,
with a0.7m blend at the preserved boundary. Intermediate arrays retain source triangle
IDs and barycentric interpolation weights. Temporary clay geometry does not yet transfer
UVs/reference attributes or establish a production asset. Read `remesh-study.json` and
inspect both images before choosing further work; no unviewed output is accepted.

Actually viewed both remesh images: long ledges improve, but fine erosion and face
faceting remain too strong. The remesh contains194234/247318 faces, compared with
219714/405106 in43. Original vertices and exact disk boundaries stay fixed.

`relief-study.py` changes only that remesh's relief:35percent erosion amplitude and
0.045/0.010m medium/fine noise. Actually viewed quiet-detail/context: significantly less
chatter, with some long courses and stepped joints still visible.

`bounded-shading-study.py` then holds quiet geometry fixed and tests final25-degree
normal-fan deviation limits. Actually viewed both images: cleaner continuous surfaces,
while larger breaks stay sharp. Unlike the earlier transitive fans, the final normals
cannot swing behind their faces. Selected-face encoding is0.0353/0.0849degrees.
Outside selected faces the temporary study did not reproduce the old smooth flags,
so its larger outside errors are not passed off as source qualification.

These10 viewed study images led to saved45 with complete attributes and explicit fan
boundaries; see `../cliff-cage-v045/README.md`. Study44 has no saved blend or native asset.

MCP control directory: `gates/mcp/aaa03-cliff-cage-source-30`.
