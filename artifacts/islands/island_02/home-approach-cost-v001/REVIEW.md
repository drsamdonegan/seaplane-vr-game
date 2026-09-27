# Home approach rendering cost — AAA186

The refreshed H182 environment remains the delivered version. This pass localizes
the remaining home-island cost and identifies the next geometry experiment. It
does not lower resolution, remove plants, or change production assets.

## Packaged approach

The existing `new-island-sky-seam-1` package followed 720 diagnostic camera poses
from north of the home island through its entrance to the inner lagoon. This is
a camera review, not an input-driven flight or a collision/landing test.

Three passes used screen percentage 100 / 50 / 100 at output size 1600x900. Each
recorded 750 CSV rows: five leading rows, 720 consecutive route poses, 25 trailing
rows. All 2,250 actual camera positions and forward vectors match the plan.
The simulation step is fixed at 1/30 second; these GPU comparisons do not establish
real-time frame pacing or headset performance. The 27 sparse screenshot requests
have their neighboring frames excluded from the measurements below.

| Route poses | Full-resolution GPU ms | Half-resolution GPU ms | Full shadow depth ms | Full RHI primitives |
|---|---:|---:|---:|---:|
| 0–119 | 27.154 | 24.187 | 2.158 | 16.49 million |
| 120–239 | 32.140 | 28.995 | 6.094 | 19.26 million |
| 240–359 | 36.141 | 32.409 | 10.301 | 22.92 million |
| 360–479 | 35.392 | 32.231 | 11.972 | 21.70 million |
| 480–599 | 32.675 | 28.709 | 10.871 | 18.78 million |
| 600–719 | 29.612 | 25.595 | 8.999 | 15.12 million |

Full values average the two bracketing section medians. GPU baseline drift stays
below 0.614%. Half resolution means one quarter of the nominal rendered pixels,
yet GPU time improves only 8.93–13.57%. Primitive counts differ by at most about
1.8%; they are aggregate RHI submissions across passes, not unique tree triangles.
These results support geometry/deformation/shadow work as a more useful target
than further pixel-shader cleanup. They do not isolate a single tree cost.

Actually viewed: full-resolution offshore pose 0, entrance pose 360, restored
inner-lagoon pose 719, and half-resolution entrance pose 360. The half-resolution
sample visibly loses leaf and cliff-edge definition and is diagnostic only.
The sparse image review does not establish continuous transition quality.

## Fresh native geometry inspection

Serial Unreal MCP editor 15700 confirmed the complete 625-actor delivered world
and all 21 home canopy meshes/placements/material bindings. Two representative
trees were inspected by material section at LOD0 and LOD1. No scene/asset was saved.

The mature tree has 258,427 near triangles: 240,077 leaves (92.9%), 10,917 trunk,
and 7,433 twigs. Its held-distance LOD has 8,116 triangles. The small-tree model
has 31,907 near triangles and 22,874 at LOD1; its 14,648-triangle card section is
unchanged between those two LODs. See `geometry-inventory.json` for exact bindings.

One mature near-leaf section was exported directly from native render buffers.
It has 321,949 vertices. Only six vertices have identical exported position,
normal, UV and tangent attributes, so duplicate removal is not useful here.
Index connectivity has 40,936 pieces. A position weld used only for analysis gives
35,885 pieces; these are not a reliable count of whole authored leaves. Most pieces
have 5–11 triangles and are curved: median extent 12.92 cm, median plane-fit error
0.749 cm. The 6,867 planar pieces are already single triangles. Thus a lossless
planar cleanup is not the next solution either. Raw buffers, hashes and the
reproducible analysis are retained in `native-leaf-buffers.zip`.

## Next bounded implementation

Prototype reduced tessellation of the mature near-leaf geometry on a separate
tree asset, using Blender MCP for authoring. Retain authored leaf placement/count,
canopy envelope, surface shading, wood/twigs, wind, original bounds and LOD
thresholds. Measure geometric deviation and inspect close leaves plus moving
entrance/aerial views before expanding to other variants. Do not replace the near
model with the old far cards or repeat the rejected cutoff/bounds trials.

The high-detail leaf section is now the evidenced candidate, not a guaranteed
optimization. Save/reopen, moving review, timing and playable delivery remain
required if a candidate earns adoption.

## Preservation and remaining work

The packaged process exited 0. The editor verified/reloaded the exact production
world and closed. `preservation.json` checks map/package/launcher identities, all
21 original tree meshes, and the 19 tracked plus 31 external unrelated files.
No native owner remains. Native process logs, command files and plan are archived
with member hashes. CSV byte hashes and PNGs are retained alongside this review.

Full AAA acceptance, a current input-driven journey, and physical headset
performance remain open. This pass is evidence progress, not goal completion.
