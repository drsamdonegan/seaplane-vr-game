# LeafPolish01 — island-specific leaf coverage

NI-AAA remains active. This is a foliage filtering improvement, not final tree/environment
acceptance. Parent checkpoint d0ca32f0ceef6c074f92b6638b74a177cd73bb3e.

The approved ShoreFinish01 Blender source, all tree meshes, placements, colours, normals,
root deformations, LODs and shadow settings remain unchanged. No new external artwork.
Three existing mask-bearing textures are duplicated into `LeafPolish_V1Trial`; ten leaf
materials are duplicated and their texture references replaced. Thirty-eight leaf slots
across the existing 21 canopy groups use these copies. All 1,162 plants remain.

`inspection.json` records original texture filtering, material graphs, masks, LOD triangle
counts and component flags. `coverage-proof.json` records copies and compile results.
`material-graph-delta.json` proves all ten graphs differ only in three texture references.
Alpha coverage preservation is enabled on the red channel of the single-leaf mask and
the alpha channels of the two cluster colour textures. No extra texture samples/nodes.

The initial .333 threshold preserved coverage at the hard clipping threshold but made
some small plants too sparse under MSAA. It is not the retained result. The revised
.6665 threshold is halfway between the material clip and 1. Engine MaterialTemplate.ush
`DiscardMaterialWithPixelCoverage` remaps raw mask by `(mask-clip)/(1-clip)` for MSAA;
TextureCompressorModule.cpp preserves the selected threshold through its mip chain.
This is an empirically reviewed threshold, not a guarantee of perfect MSAA coverage.
`coverage-msaa.json` contains previous and current native values. Original images and
materials remain unchanged. Source texture group, compression, filtering, dimensions,
colour space, normal flip and streaming settings are retained on the copies.

Authoring runs through serial official Unreal MCP, NewIslandTools.operate,
`ART_ROCK_PATCH_LEAF_POLISH1_*`; existing dispatcher loads `native-pilot.py` each call.
Native copies are explicitly compiled/saved, then canonical map saved. Saved by PID25460,
verified by fresh PID17916. See `saved-manifest.json` for 13 asset hashes, source/map/data
hashes; `world-candidate.json.gz` and `surface-fields-verified.json` for exact world and
extra plant/light/beach fields. Map bc3fa4f3cbf23c18de33a6372148931d16045e70f0880231c2f8e5dde6897cad.
BuiltData148e438f... unchanged. `JourneyBeforeLeafPolish.umap.rollback` preserves2635ee82....

Visual evidence: baseline, .333 control, .6665 close/overhead/beach views; actual native
40-frame baseline and candidate camera moves. Leaf silhouette continuity and small-plant
coverage improve, while leaf cards/shading remain visible. No disappearance of whole
trees observed in the inspected sequence samples. Sparse captures do not prove absence
of shimmer/pop at full frame rate, stereo performance or ordinary gameplay.

`perf.py` alternates original/candidate materials for four 600-frame captures, same editor
camera. `performance.json`: paired GPU median differences -0.00475/+0.03720ms, median822
draws, approximately21.72–21.84ms total GPU. CSV system resolution1920x1080; actual native
viewport captures2038x788. Do not label the CSV system resolution as viewport resolution.
Close editor scene is expensive; these are scoped comparisons, not native90Hz acceptance.
First mature prototype has LOD triangles258676/130013/67088/29328 versus neighboring
groups258676/10122/8347/8347. This measured outlier is the next foliage cost investigation;
preserve accepted near geometry/root data and check silhouette transitions before changing it.

Failed/limited operations retained honestly:
- Initial PREPARE used an unavailable Python object enumeration API after one saved
  texture and one unsaved material. Verified untouched world, removed only that owned
  unsaved duplicate, then used the existing MaterialEditingLibrary expression API.
- High-resolution motion screenshots triggered the engine's existing SM5
  CustomDepthWorldUnits debug-material compile fallback;50s watchdog restored scene.
  Replaced by lightweight camera callback plus serial native CaptureViewport client,
  yielding40frames per move. No project leaf-material compile failures occurred.
- Fresh camera capture was queued immediately before shutdown and produced no image.
  Fresh graph/world verification succeeded; no fresh native screenshot is claimed.
- Build1 preflight caught the exiting editor and launched no build child. Evidence
  preserved; build2 starts after the owner exits. No broad process termination/retry.
- The first restoration of a generated build log encountered a transient Windows mapped
  file lock. Its generated copy was preserved; the idempotent retry after runtime exit
  restored both original log byte sequences. All seven unrelated tracked edits remain exact.

Delivery helpers target `new-island-leaf-polish-2`, four packaged views and600-frame CSVs,
full source/cook/archive verification, normal startup contract and both launcher selectors.
Consult the audit README and package receipts for completed delivery status. Previous
ShoreFinish1 archive is preserved. No flight/taxi/headset/user visual approval is invented.
