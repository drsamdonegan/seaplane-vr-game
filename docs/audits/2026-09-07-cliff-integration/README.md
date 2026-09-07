# Cliff patch joins — 7 September 2026

**The abrupt scan edges are measured; the first source taper was rejected before saving.**
The production cliffs and current EF7 terrain remain unchanged. EF3 has used two of its
three native visual cycles; this inspection and failed source preparation did not import,
render or save a new candidate.

Blender MCP inspected the current `LagoonReshape.blend`, SHA
`ce5d3d8bb1fade00d722bfd34b61cc5261be2aaea8084495796ee2fdf3f0423a`.
It contains the five current backing cliff meshes and three scanned sections. Radial rays
from the lagoon centre at each open boundary vertex's height all hit the backing.

| Scan section | Boundary vertices | Median gap | Maximum gap | Vertices over 0.5 m forward |
|---|---:|---:|---:|---:|
| 01 | 4,976 | 0.241 m | 4.795 m | 1,195 |
| 02 | 4,976 | 0.249 m | 4.789 m | 1,349 |
| 03 | 4,354 | 0.243 m | 4.719 m | 1,122 |

Positive gaps are toward the lagoon. These are radial boundary distances, not nearest
surface distances or native collision measurements. They support the abrupt patch edges
visible in the [saved pier view](../2026-09-07-groundcover/native-1/pier.png).

The attempted treatment pulled vertices near an open edge toward the backing with a smooth
6 m geodesic taper and a 4 cm boundary inset. It stopped in the first scan section at the
unchanged conservative normal-rotation guard: 3,019 faces rotated by at least 90 degrees.
A read-only repeat of the calculation found no new degenerate triangles and four radial
facing-sign changes on almost tangential faces. A large normal rotation alone does not
prove a fold; the candidate has neither a visual witness nor an accepted geometric result.
The guard was retained, and no source asset, export or production file was published.

The rejected helper and its original executed version are retained. Its profile now refuses
an unchanged rerun. Next prepare an edge treatment that preserves the existing scan relief,
such as an explicitly fitted transition surface, before the remaining EF3 native review.
That work must use the current EF7 backing, retain route clearance, and improve matching
native views. Do not spend the last cycle on an unreviewed global projection or revive the
parked EF2 block generator.

Blender 22100 ran at BelowNormal priority with no render/GPU work. Final MCP readback found
the original 74-object source clean and byte-identical, and no candidate directory. The
owned process closed at 21:42:47 Sydney; a subsequent process and listener check found no
22100 process or port 9876 listener. The separate physical-cockpit headset package remains
open and untouched. No Unreal calls, C++ changes or unchanged runtime tests were made.

`evidence.zip` retains discovery, inspection, original failed helper, requests/replies,
geometry samples, process receipts and logs. `evidence-index.json` binds every archived
file. This is diagnosis toward environment finishing, not AAA or headset acceptance.
