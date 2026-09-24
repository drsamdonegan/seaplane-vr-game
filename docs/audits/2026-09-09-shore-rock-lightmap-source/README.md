# Shore-rock lightmap source

Both existing shore-rock meshes now have a verified additional lightmap channel across all four authored LODs. **These sources have not yet been imported or bound in Unreal.** The production map remains commit48e42d11, 375 actors /1,318 packages. No bake or art-cycle reset occurred.

The visible problem is the deeply dark stone beside the beach. Earlier native diagnostics identified unbuilt lighting, and these two meshes have only their material UV channel. This preparation supplies dedicated lightmap charts while preserving all39 placements, original texture mapping and the accepted rock shapes.

## Accepted source

Use `artifacts/environment/shore-rock-lightmaps-v3`:

- `SM_ShoreLedge_01.blend`: SHA256 `c8f9ac82ccaf7c64c607fbcc56f611926b7ceff62691113432c029229eef1a12`.
- `SM_ShoreBoulder_01.blend`: SHA256 `f097876c8b9a549ffe5987606e998939eb33d2759da03887b5ec4960dc4a3b29`.

Each file retains its four original objects, geometry, normals, smoothing, material slots, colour attributes, transforms and UV0. Only UV1 is added. Density checks use conservative maximum placed scales:1.8 for21 ledges and1.6 for18 boulders.

| Mesh | LOD0 at1024 | LOD1 at512 | LOD2 at256 | LOD3 at128 |
|---|---:|---:|---:|---:|
| Ledge, minimum texels/m |16.952|36.226|17.190|8.128|
| Boulder, minimum texels/m |96.172|58.779|31.906|14.055|

All eight full layouts pass: zero overlapping triangle pairs, zero collapsed UV faces, unit-square bounds, four-pixel chart separation and4.5-pixel borders.1024 is provisional; native allocation and whole-scene budget acceptance remain pending. Halving these fixed layouts violates chart separation.

The append-only FBX export preserves **every original parsed FBX payload** and adds only UV1 plus its binding. Independent readback proves all original coordinates, topology, normal/tangent data, UV0, colours, smoothing/material data, axes, units and metadata are unchanged. Authored UV1 matches the saved arrays exactly. Fresh Blender reopening confirms every saved array for all eight LODs, with both sources clean.

## Rejected preparation retained

The original UV0 charts fail simple lightmap repacking feasibility. Smart projection in v1 still has overlaps and insufficient distant-LOD density at512 base. An initial script failure came from a stale UV-layer reference across Edit Mode; reacquiring the layer resolved it. Diagnostics ruled out degenerate source/export geometry. The original seam flags are preserved.

Conformal unwrap using the original seams produces much better v2 charts at1024, but full validation finds remaining folds. V3 separates only faces selected from those measured overlap pairs into area-matched individual UV triangles, then repacks. It changes no mesh triangles or UV0. It peels98/57/52/32 ledge faces and6/9/10/2 boulder faces across LOD0–3. Full overlap checks then pass without a threshold waiver.

The source preparation ran through Blender MCP in owned PID41288. Final fresh-source verification passed and the process closed at15:07 Sydney; graphics was explicitly returned to controls for the aircraft bake/import work.

## Remaining integration

The two original meshes use **BlockAll with complex-as-simple collision**. Import must preserve body setup settings, section collision, bounds, material slots and all original LOD thresholds. Verify native original-versus-candidate render data and per-component collision traces before binding; these are not render-only pier objects.

`shore_rock_lightmaps_native.py` is prepared but has not been executed. Source helpers and full layout/export verifiers have run; syntax checking alone is not native validation. The next coordinated GPU slot should inspect original assets, import, compare all eight LODs, verify collision, review actual views, explicitly save and verify a fresh load. Then continue remaining terrain UV/allocation preparation before the last C-L1 bake. AAA quality, the current combined package and physicalPSVR2 acceptance remain unproven.

`evidence.zip` contains86 raw inspection, preparation, failure, validation and fresh-source receipts; `evidence-index.json` hashes every payload. Source bundles, exports and successful layout reports are tracked separately. The earlier512 memory scenario is labelled provisional and is not the residency estimate for the current1024 source candidate.

## Native import rejection and next correction — 15:47 Sydney

Main editor22144 imported both derivatives without binding them. All eight native source layouts equal authored UV0/UV1 exactly, and all eight rendered original geometry, winding, shading basis and UV0 comparisons pass. Unreal StaticMeshBuilder calls UVsEqual with a fixed1/1024 tolerance (Engine/Public/MeshBuild.h:61); six LODs merge nearby new UV1 corners. The base ledge gains13 overlaps and base boulder7, so the import is rejected. [Full measurements](native-v1-rejection.json) retain the failure. The39 original rocks pass4,212 component traces with positive controls; the new derivatives were not bound or claimed collision-accepted.

Both unsaved, unbound imports were explicitly discarded through MCP. Editor22144 exits clean15:47:43, production375actors/1318packages and mapSHA87b74f667e711b18223488e2287784ada8ecb1cbbbe07ad1563b39533510cdd3 unchanged. No bake. GPU returned to controls for its isolated aircraft correction.

Prepared source correction: append unused UV2 containing UV1 scaled by2^24, so distinct UV1 corners cannot meet the engine welding tolerance. Existing source geometry, materialUV0 and lightmapUV1 stay exact; the render retains the lightmap at channel1. The [numeric separation prediction](guard-separation-prediction.json) passes all8LODs, but the correction is not authored/exported/native-verified yet. Author through Blender MCP, verify fresh source/export, then repeat native layout/collision/render checks before saving. Additional vertex-buffer cost must be recorded.

## Guard source completed — 16:16 Sydney

Blender MCP9996 authors the unused UV2 guard in `artifacts/environment/shore-rock-lightmaps-v4`. All eight source objects preserve exact geometry, basis, material assignments, UV0 and lightmapUV1. Guard coordinates preserve distinct float32 UV1 values beyond Unreal's1/1024 merge tolerance. Both four-object source files reopen clean with all arrays verified. Final source hashes: ledge `e4a0c55fb140fa33ae8205e5a09c358bf33d6272df1a6ab0ddd4fdbcbdbce3f4`; boulder `1a3d5549ca45b06899a49cbc0854f6d16a0ed09ee84499710929eadaf62a6ada`.

Use **v4/export-v2 only**. The first export omitted UV2 due to a source-revision/FBX-version variable shadow; it is retained as rejected evidence. Corrected exports independently verify all original FBX nodes byte-exact after removing only appended UV1/UV2 bindings; both new channels equal the saved source arrays. Native import and guard effectiveness remain unproven. Editor/physics/bake gates are unchanged.

Blender9996 closes after the fresh clean check16:16:58; graphics returned to controls for final aircraft wear/tests/package. Main aircraft baseline is changing under controls ownership, so native shore helpers must pin its final receipt before running. A beach binding helper is also prepared, unregistered and unexecuted; the verified1024 candidate still needs a native allocation/bake review.

## Production integration and fresh verification

The guarded imports pass all eight native source/render comparisons. Original geometry, winding, complete shading basis and materialUV0 remain exact; rendered lightmapUV1 now equals the source exactly, with no overlap/collapse and four-pixel padding. See [native results](native-v2-integration.json). The guard adds801vertices and approximately1.023MiB of full-precision UV payload shared across39instances; [buffer accounting](guard-buffer-accounting.json) excludes other buffers and lighting memory.

All39 production rocks are bound to the verified derivatives. Before/after4,212component collision rays retain exact hit masks, points and normals. Three held native views show no new silhouette, contact or material-scale regressions. Two new mesh packages and the map save explicitly; all other final-aircraft-baseline packages remain unchanged. Fresh editor23000 verifies375actors/1346packages, saved metadata/LODs/collision and clean hashes. Receipt: `gates/mcp/shore-rock-lm-scene-fresh-audit-1`. Shore checkpoint mapSHA e8f51c5fcc88e050871911bbdfdc9780954096fdffaf0c26efe8b4320c499493; subsequent beach integration supersedes it.

[Allocation and visual review](scene-review.json) accepts lighting preparation only. The1024base fixed layouts need their padding; no claim that a different512repack is impossible. One coefficient-pair full-mip scenarios across39four-LOD instances are69.07/138.13MiB for8/16byte blocks, excluding atlas slack and other lighting layers. No bake occurred; one light still reports79unbuilt primitives. Broad cliff darkness/terraces, actual baked quality, whole-scene memory and PSVR2 remain open.
