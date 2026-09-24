# Fuller crown prototype — unassigned

The second island retains the smaller 260.37 × 253.98 m footprint, cosy enclosed lagoon,
real roofed sea arch and accepted barrel jetty. This trial changes no saved map population.
NI-AAA remains active and incomplete.

The licensed IslandTree02 source improves fine leaves and split-trunk detail, but the
native aerial comparison loses canopy coverage. The isolated diagnostic shows an open,
yellow-green crown and conspicuous pale branches rather than the dense green woodland in
the references. **Keep CrownPrototype_V1 unassigned.** Do not run full-population cost tests
or treat technical import verification as visual acceptance.

## Visual evidence

- [Actual full-scene aerial before](aerial-before.png) and [candidate](aerial-prototype.png).
  Twelve broadleaf instances change temporarily; the other 810 plants stay original.
- [Isolated original](isolated-before.png) and [isolated candidate](isolated-prototype.png).
  These are actual Unreal captures with the other 20 canopy groups temporarily hidden in
  BOTH conditions. They diagnose the asset, not the finished environment or its lighting.
- The first full-scene close view at 18 m and second at 8 m are substantially occluded by
  neighbouring trees. They are retained in raw evidence; the isolated pair resolves that
  visibility problem. No image was edited or generated to improve the apparent result.

The original coarse polygon crowns, repeated broad cliff bands, regular arch relief,
offshore mesh seams, uniform shore, unfinished jetty/camp and lighting still need work.

## Source and native checks

Input: `artifacts/environment/coastal-crown-v1/CoastalCrown.blend`, SHA256
`8bf55648b16716196eeed66fb7b0212b9443eb93523a464064ddeffc61da0e97`.
This existing CC0 Poly Haven IslandTree02 source and its textures remain unchanged.
No historical home-island builder or rejected whole-tree impostor campaign was rerun.

Output: `artifacts/islands/island_02/crown-prototype-v001/DriftwoodCove_DenseCrown.blend`,
SHA256 `e6517abd2827001f391e41fb12fb9829815ecac345c36152036611962aa5c15b`.
Four LODs retain 258,676 / 130,013 / 67,088 / 29,328 triangles, concave leaf outlines and
UVs. Root origin stays fixed; all LODs fit the original broadleaf_a_00 bounds. The fitted
source preserves inverse-transpose custom normals, with maximum fit error 0.01792°,
no zero corner normals and no zero-area triangles. These triangle counts are not a
performance qualification; the far representation remains expensive.

First authoring request failed before mutation because Blender 5.2 removed the old
`normals_split_custom_set` API. Live inspection found the existing FLOAT_VECTOR/CORNER
`custom_normal` attribute; writing that attribute preserves the original source method.
First export's all-triangle assertion failed on concave leaf polygons, before any FBX.
Export-2 copies Blender's evaluated triangles and exact original per-corner UVs/normals
to a new temporary export mesh, avoiding bmesh reconstruction. Saved source is reopened
clean after rendering/export. Four FBX payloads match the source arrays and normals.

Native folder `/Game/SeaplaneVR/Islands/Island02/CrownPrototype_V1` holds one four-LOD mesh
and three island-only material copies. All compile/save calls pass; copied materials
explicitly support HISM and dithered LODs. No added collision. Full source/native position
error is 0 cm, no zero source/native normals; maximum packed-normal angular differences
are 0.38363 / 0.38235 / 0.37922 / 0.38137°, within the existing 1° limit.

The first host verifier falsely paired nearby trunk UV seam coordinates after rounding
UV sort keys to three decimals. The diagnostic shows zero positional error, actual UV
error at most 5.14e-8, and valid normals. Sorting by unrounded UVs fixes that identity
ambiguity. No position, UV or normal tolerance was relaxed; native assets were unchanged.
The failed assertion and diagnostic are recorded in `sorting-diagnostic.json` and this
audit. This does not qualify the earlier TreePrototypes_V3 source, which has zero normals.

## Restoration and limits

Full comparison: eight frames, 114.23341 s. Closer pair: two frames, 27.30852 s. Isolated
pair: two frames, 27.51753 s. Every run returns TREE_COMPARE_RESTORED with no restore
errors, restoring mesh/material bindings, all 822 poses, neighbour visibility, full
observed scene, camera, game view and throttle under the existing scene contract.
Separate status reads confirm no active callback. Home remains 529 actor records and
1,697 protected original package hashes; owned island actor count stays 41.

Saved map SHA256 remains
`4957c8170d7b343b19776d979a8b7620c1db57e827b141afb25933a8ccf7e965`.
Blender 23540 and Unreal 24344 close cleanly, with host exits recorded. No C++ or Blueprint
source changed. No fresh-editor qualification, cost test, played movement, new package,
stereo evidence or final AAA/user approval is claimed for this unselected prototype.

`raw.zip` contains exact source-control requests/responses, source previews, editor
logs/control, native geometry readbacks, comparisons, restoration observations and exit
receipts. `archive.json` records its member count/hash and source/native asset hashes;
every archived payload hash and ZIP CRC is verified.

## Next source study

Build a dense crown from three-dimensional leaf clusters within the existing crown lobes,
using the verified licensed leaf shapes/UVs as donors. Preserve the current root and route
envelopes and the reference's connected woodland volume; avoid another thin whole-tree
replacement. Inspect the current crown components and donor leaf groups in Blender first.
Prototype one broadleaf with cheaper near/far geometry and consistent dark green coverage,
then inspect source silhouettes/LODs before any native import. Distinguish this cluster
study from the rejected historical eight-triangle whole-tree impostor. Keep all prior
sources and rejection evidence. Native full-scene and moving checks must precede rollout.
