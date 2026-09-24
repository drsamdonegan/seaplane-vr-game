# All remaining small trees replaced

The user approved the natural trees and requested replacement of all remaining bulky
low-poly originals on the new island. SmallPlants_V1 replaces **589 trees in three groups**,
preserving the previous **233 improved crowns**, all **822 placements**, 18 terrain objects,
the compact enclosed lagoon, the rock arch, jetty and home island.

[Before close view](before-close.png) · [New small trees](candidate-close.png) ·
[Saved island](retained-aerial.png) · [Saved arch](retained-arch.png)

## Source and import

The existing CC0 Poly Haven `tree_small_02` source is unchanged. Exact UV correspondence
recovers 2,437 leaf sprigs with maximum coordinate error 3.94e-7 m. A 4096² atlas contains
three views of each of four sprigs and 16 actual bough clusters. Near and distant foliage
share one colour encoding. Three shaped variants remain inside the original envelopes.
LOD triangle counts are 31,907 / 22,874 / 3,513 / 1,587 per variant.

Simplified wood had zero averaged normals where opposing branch faces cancelled. Only
invalid corners were repaired from nondegenerate face normals; valid corners were preserved.
Source meshes have no zero normals or zero-area triangles. All 12 FBX files match their
export arrays and all 12 native LODs match their source, including normals, UVs and winding.

The first individual-corner sorting check falsely paired overlapping branch corners and
reported large normal errors. Its failed receipt is preserved. The replacement opt-in
check proves a one-to-one match of complete triangles with unchanged tolerances and
duplicate multiplicities. All 36 material sections pass: position error 0, UV error below
2.99e-8, normal error below 0.382°. Five counterexample tests confirm that real normal/UV
corruption, missing duplicates and inconsistent winding fail.

Fourteen versioned Unreal assets contain three meshes, three materials and eight textures.
The complete 840-object Blender world source is `canopy-v018`:
`e06793dc2d783242582ccec896a9ac065e64e4fceed8f047aa4bcd3df6d61b75`.
It was saved and reopened clean with every source image resolving.

## Review and performance

All eight matched native images were reviewed with all 822 plants visible. Fine branching
and foliage replace the faceted lobes; the thinner silhouettes expose more ground. Four
of 56 sparse native motion frames were reviewed across the angular 12–80 m camera path.
Colour and branching remain broadly consistent in those samples. These captures do not
prove smooth video, stereo quality or exhaustive LOD transitions.

Six balanced aerial captures, 240 frames each, measured candidate GPU medians of
8.879 / 8.800 / 8.816 ms. Paired increases were 0.409 / 0.290 / 0.314 ms. Draw calls fell
by about 27 and allocated GPU memory was unchanged. This is a limited D3D11 SM5 desktop
sample, not a headset or whole-game 90 Hz pass. Each review restored exact world state,
native bounds, package hashes and settings, then passed the separate reload check.

## Saved state and remaining work

Saved map: `77b3bdf87843677445d481ddfaec8e445bdd762433f454182ee4e8437c1b9386`.
Canonical canopy: `new_island_canopy_v18.json`. Full save checks pass: 822 roots/poses/bounds,
105 cliff contacts, 19 depth samples, seven route sweeps and 16 jetty contacts. The same
529 home actors, 1,697 protected packages and 41 destination actors are preserved.
Fresh Unreal process 13112 repeated the full audit successfully with the same source and
map hashes. The retained aerial and close views were inspected; the saved plants persist.
The fresh entrance view was inspected: the roofed navigable passage and enclosed lagoon
remain intact. Existing cliff repetition and hard water/shore joins are still visible.

The user approved the tree replacement; NI-AAA remains active. Regular bowl/cliff forms,
pale shoulders, shore and water joins, jetty/camp detail and lighting still need work.
The public launcher still uses the older lagoon-ripples1-1 package. Current packaging,
played arrival and final environment/performance review remain outstanding.

Raw source attempts, failed diagnostics, geometry proofs, matched images, sparse motion,
timings and retention receipts are preserved in `raw.zip`, with per-file hashes in
`MANIFEST.json`. `archive-verification.json` records the archive and tracked asset hashes.
Scoped Git verification is in the raw `aaa05-small-plants-checkpoint-1` directory.
