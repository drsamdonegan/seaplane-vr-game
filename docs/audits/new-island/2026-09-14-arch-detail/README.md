# Compact island — arch surface detail

V24 is retained in the saved Unreal map. The compact island remains about260.37×258.01m,
with the enclosed lagoon, natural arch and accepted barrel jetty. This is an incremental
AAA-03 art checkpoint, not final AAA or VR acceptance.

## Actual comparisons

- [Entrance before](entrance-before.png) / [retained](entrance-retained.png): less regular
  broad banding, finer uneven erosion and broken ledges.
- [Underside before](underside-before.png) / [retained](underside-retained.png): physical
  relief across the formerly plain roof. Its brown soil-like material is still a visible
  mismatch; inspect surface projection and replace with credible shaded limestone next.
- [Compact island](compact-island.png) / [lagoon from arch](lagoon-from-arch.png).

These are actual Unreal captures. Source neutral previews and sparse native motion frames
are in raw.zip. Frames000/029/057 were inspected offshore, beneath the arch and in the
lagoon. Camera traversal is not a played flight/taxi test or smooth video.

## Source and checks

V24 starts from retained V21. It attenuates coarse front-face depth variations, refines
rock-interior triangles, filters measured CC0 coastal-cliff erosion to the mesh spacing
and displaces it along smoothed surface normals. Actual cliff joins, whole base-contact
triangles, non-rock faces and plant-root neighbourhoods are pinned. No licensed reference
photo was used as a distributed texture.

Eighteen manifold solids contain1,351,828triangles. The arch has229,762triangles,189,220
more than V21.15,265original arch vertices changed, maximum2.736231592m. All17other meshes,
468shared seam vertices and triangles touching the protected base at/below4m are exact.
Full16×8m triangle/box passage,153rays,9arch contacts,19depths and jetty hinge checks pass.
Canopy-v012 rechecks822plants without changing any transform. Maximum root-footprint
relief remains0.599807739m against0.6m.

Unreal import/replacement/check/save and fresh-editor audit passed. All18native meshes
match source coordinates exactly;105terrain contacts,19depth samples,7route sweeps,
16jetty contacts and822plant root/bounds/spatial checks pass.529home actor records and
1,697protected packages are preserved. The map has41island actors. No C++ or Blueprint
changes were made.

Fresh motion review:41.3320791seconds,58native PNGs,2,631camera samples, no restoration
errors or dirty packages. Separate status/cancel checks reported inactive. Blender8896,
Unreal8780 and fresh Unreal12864 exited cleanly; no scene owner remains.

Existing CustomDepthWorldUnits D3D11 compiler errors and collision-export/CPU-access
warnings remain in engine logs; session errors recovered on reconnect. These checks do
not establish clean engine logs, cooked CPU access, stereo quality, shimmering acceptance,
or the cost of added detail. The public launcher still selects the older package.

## Rejected studies

V22's first three attempts failed before a source save: custom-data layer creation
invalidated BMesh vertex wrappers, then partial-edge subdivision/triangulation produced
13nonmanifold edges. Explicit conforming triangle splits resolved the topology issue.
Saved V22 nevertheless altered367protected base triangles and produced jagged relief.
V23 protected whole base triangles and passed source checks, but unfiltered detail still
aliased in close views. V24 adds bandwidth filtering and smooth displacement normals.

V22/V23 were never imported or assigned. Their original authoring recipes inherited the
V21 native destination and must never be imported. V24 was authored with its own
Massing_V24 destination; all authoring-config and manifest hashes are preserved.

## Durable checkpoint

- Map: `81664f16dce715cbf4e2841678beaad31a3ae332da46d47e726e9c4368919d8d`.
- V24 Blender source: `a75530eef6e82eec212253e3fa683d867c2db4ce57a3509230221df1b9fcac0a`.
- Canopy-v012: `9b0038ebee6e724c3c073e642c89db810850354c89a5e6e4e715288f8e752305`.
- Native expectations: `17e468fb6a1a7bd3522f3b6c4522b9c4fb457cdd41d5227ac88a25b1aeefe0bc`.
- First-contact expectations: `3a21e1a1399624fc6f40c3ea8bd0b9026c6500e518a0dbad90173d482a38c3d7`.
- raw.zip:284payloads plus manifest,189,580,833bytes,
  SHA256`4dd7305b20eeae0698af9eeffe74d320ab35f482176f7323afab8fac3dc73ca7`.
- [checkpoint-files.json](checkpoint-files.json) pins188source/native/helper files.
  [archive-verification.json](archive-verification.json) records verified ZIP CRCs/hashes.
  [staged-verification.json](staged-verification.json) confirms all188pins also match
  the staged Git content, including LFS object hashes.

Bulky source folders retain their original project paths through verified junctions:
massing-v003..024 and canopy-v008..012 on D:/SeaplaneVR-SourceStorage/island_02. Both latest
storage inventories are archived. Preserve junctions and targets. The V21 checkpoint
64ea4c63 is rollback. Continue from the single NEW-ISLAND block in GAME-STATE.
