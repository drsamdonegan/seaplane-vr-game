# Dense leaf-cluster source and native pilot

The V3 pilot replaces the coarse crown surfaces with dense textured leaves and scanned
wood while retaining the original crown volume. The isolated native comparison shows
a clear detail improvement. It remains **unassigned and unfinished**: the visible leaf
pattern is too large, the individual crown clumps are rounded like topiary, and colour
still needs integration. This direction is worth refining. It does not satisfy NI-AAA.

![Native original](isolated-before.png)
![Native cluster prototype](isolated-prototype.png)

## Source and revisions

- Blender source: `artifacts/islands/island_02/leaf-clusters-v003/DriftwoodCove_LeafClusters.blend`,
  SHA256 `fac0392608019399b65978e86c6aadda4c709b8d9a9354f25282de622124749c`.
- The pinned original `Canopy_Normals.blend` broadleaf_a_00 contains 51 main crown lobes.
  These guide coverage; its root and all-LOD bounds remain the envelope.
- Licensed donor leaves, UVs and custom normals come from the verified fuller crown
  source. Original source and textures are unchanged. CC0 source provenance remains in
  `artifacts/environment/forest-source/island_tree_02/provenance.json`.
- Four bouquets of 384 three-dimensional donor leaves are baked to 2048-pixel albedo/alpha
  and normal atlases through Blender MCP. Albedo is unlit emission, not baked sunlight.
  Every tile edge has zero alpha. Maps and the bake source are in `leaf-clusters-v001`.
- Atlas-backed crossed, curved cards form the volume; near LODs add individual leaves.
  V1 source views exposed unsupported clumps and flat distant planes. V2 adds 50 branch
  connections, expands interior lobes within existing bounds and increases far cards.
- V2's first preview failed because inherited objects caused `.001` suffixes despite
  the manifest's requested names. V2 is preserved. V3 removes predecessor objects before
  authoring and asserts exact names after saving/reopening. Geometry and shading match V2.
- Four LODs: **19,128 / 9,013 / 5,585 / 4,477 triangles**. All retain their root and fit
  the original bounds, with no zero-area triangles or zero custom corner normals.
- Source renders show a consistent silhouette between LODs. They are supporting evidence;
  this is not proof of native LOD transitions in motion.

## Native import and comparisons

Destination `/Game/SeaplaneVR/Islands/Island02/LeafClusters_V3` contains one mesh, four
copied materials and two new textures. Shared source assets are untouched. Dithered LOD
and instancing usage are explicit. The prototype introduces no collision. Export material
roles have stable names independent of Blender's material suffixes.

All four FBXs pass the exact position/triangle/material/UV/normal correspondence check.
All four Unreal readbacks pass: **0 cm corner position error**, no zero normals, maximum
native normal angle **0.374863 degrees**. The prior verifier tolerance is unchanged.
Albedo is sRGB; the Blender tangent-normal atlas is linear with green-channel conversion
in Unreal. Materials use 7–8 samplers and 1243–1314 pixel instructions in this renderer;
these counts are not measured GPU cost.

Unreal PID6128 performed a temporary 12-tree full-scene comparison: eight frames in
133.50214 seconds. The other 810 plants remained unchanged. The close view was obscured
by neighbouring trees. An isolated four-frame close/distance comparison then hid the
other 20 groups in both conditions and restored them in 48.65935 seconds. Both callbacks
restored all 822 poses/bindings, visibility, camera, throttle and the observed scene.
Separate status checks returned inactive. Full-scene changes are subtle because only
12 of the 822 trees are replaced.

A subsequent material verifier recompiled the four prototype materials and dirtied
their packages. Its final clean-state gate correctly failed. The read-only verifier now
inspects settings/statistics without recompiling. A bounded MATERIAL_SAVE checked the
exact four dirty prototype packages, saved them explicitly and passed all checks with
clean state. The failed receipt is retained. No map, geometry or shader recipe changed
as part of this save. Import compilation had already succeeded.

## Preservation and next experiment

Blender26412 and Unreal6128 closed cleanly; both host exits were verified. The saved map
remains SHA256 `4957c8170d7b343b19776d979a8b7620c1db57e827b141afb25933a8ccf7e965`:
Water_V3, V11 terrain, Canopy_V2 placement and all 822 original plants. The 529 home actor
records, 1697 original package hashes and 41 owned island actors passed preservation.
The compact approximately260×254m island, enclosed lagoon, roofed arch and barrel jetty
are unchanged. No current package, played arrival, motion, population cost, fresh-editor
qualification or final visual acceptance is claimed.

Next, halve the atlas leaf length while increasing leaves per bouquet to retain coverage.
Keep V3 mesh, tint, lighting and cameras fixed for this leaf-scale experiment. Inspect the
new source maps, then compare with V3 in native close and distant views. Afterwards break
up the rounded clumps if they remain conspicuous. Only a qualified candidate should be
expanded to the other tree variants and tested in moving full-scene views.

`archive.json` pins all source/native packages. `raw.zip` retains control requests,
success/failure responses, source/native views, import and normal checks, restores and
editor close evidence. Every payload hash and ZIP CRC is verified by the archive helper.
