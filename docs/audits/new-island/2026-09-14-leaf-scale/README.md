# Leaf-size refinement: V3 versus V4

The smaller atlas leaves improve the fine foliage pattern while keeping dense coverage.
Large individual mesh leaves remain visible in the near view, and rounded crown clumps
still look like topiary. Keep the finer atlas as a useful refinement, **unassigned**;
the next source change should halve the near mesh leaf size, holding the crown/wood fixed.
No full-tree or AAA acceptance is implied.

![V3 atlas](v3-leaves.png)
![V4 smaller atlas leaves, same mesh](v4-smaller-atlas-leaves.png)

## Controlled change and evidence

The new Blender atlas uses 1536 donor leaves per bouquet rather than384, with nominal
leaf length0.06m rather than0.12m. It has four bouquets,6144leaves and50,816source triangles.
Both2048-pixel maps were inspected. Every tile edge remains transparent. Opaque coverage
is roughly5%lower because the shorter outer leaves reduce the silhouette extent; it is
not an exact coverage match. The source recipe and bake script are pinned alongside it.

Source `artifacts/islands/island_02/leaf-clusters-v004/LeafClusterAtlasSource.blend`:
`1da8ad9e0cba15089dccb8ed4bf577d01faacd9044fd398f1c9f7fb2df2b2196`.
Albedo `b60e026f36ca5a7687935a6534fcffa4c90d29c81d9c1e7b8a0ec9d721b8a15e`;
normal `81c702b5b4bfc2dff5bd8f885b939592a2df898221fd7042e1a03638d12ceb94`.

Native `/Game/SeaplaneVR/Islands/Island02/LeafClusters_V4` uses an inspected copy of the
V3 mesh. There is no geometry re-export or retopology. Four copied materials and two new
textures retain tint, shading, LOD settings and collision state. All four native LODs
again pass the original exact source/UV/normal correspondence check, with no zero normals
and maximum packed normal error0.374863degrees. Material and texture settings checks pass.

The comparison uses the V3 prototype as its baseline, not the coarse saved-scene tree.
Four frames in90.33481seconds cover matching close and distance views. Both conditions
temporarily hide20other canopy groups. The callback restores the ORIGINAL saved-scene
mesh/materials, all822plants, visibility, camera/throttle and complete observed scene.
Separate STATUS confirms inactive. The far view looks very similar; neither still frame
proves native LOD transitions or absence of shimmer during movement.

Blender4508 and Unreal16408 saved/closed cleanly, host exits verified. Unreal took longer
than the first10-second host wait to exit; no force termination or repeated close was used.
The seven V3 package hashes and saved production map hash remain exact. Import preservation
passes529home actor records,1697original package hashes and41owned island actors.
Production remains Water_V3/V11/Canopy_V2 with all original plants. No production map
write, rollout, performance, fresh-editor, played or package qualification is claimed.

`raw.zip` retains the source requests/results, coverage measurements, import and native
checks, all four comparison frames, restoration and close/exits. `archive.json` pins
the archive and seven new packages. Every payload hash and ZIP CRC is verified.
