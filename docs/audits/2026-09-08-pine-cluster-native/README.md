# Distant pine native preparation — 8 September 2026

**The five-asset candidate is saved and verified in Unreal, with no level references. No forest preview or quality/performance acceptance has occurred.** The existing 64-tree trial stays partial at 2/3. All 334 observed actors and all 1,215 prior Content package bytes are preserved; five new packages bring the total to 1,220.

The [Blender source checkpoint](../2026-09-08-pine-cluster-source/README.md) records the rejected 18-group draft and provisional 80-group candidate. The latter now has a separate Unreal mesh with four LODs: **36,184 / 24,234 / 2,352 / 1,262 triangles**. Close LODs retain their four original roles; distant LODs use whole retained wood and a fifth clustered-foliage role. The original saved foliage tint material remains on the close needle role. No production mesh, material or pose was edited.

## Native preparation

Serial Epic Unreal MCP session 38424 imported three 4K RGBA atlases, compiled the new masked two-sided foliage material with no errors, imported all four LODs, and saved each asset explicitly. Candidate directory: `/Game/SeaplaneVR/Environment/PineCluster_V2`.

All three atlases use BC7 RGB storage. Base colour is sRGB; encoded object normals and packed transmission/roughness are linear, with green flipping disabled. Only base alpha has mip coverage scaling, at 0.33; the material clip is 0.33. Base and transmission colours use the saved linear tint `[0.55, 0.78, 0.48]`, with source transmission weight 0.4. These settings have not received native image or mip-distance acceptance.

The material evaluates three inverse-transpose normal basis vectors in the vertex shader using UE's per-instance `GetWorldToInstanceDF(Parameters)`, interpolates them, then combines the decoded object-space normal with Unreal's Y-axis conversion. This avoids the component-only pixel local-to-world fallback and supports nonuniform instance scale. Installed UE5.8 shader definitions were inspected; successful compilation does **not** prove the resulting pixels match Blender or that actual instanced/stereo lighting is accepted.

The mesh has no generated collision or Nanite, full-precision UVs and no normal/tangent recomputation. Manual screen thresholds are `[1.0, 0.4, 0.15, 0.05]`. These deliberately move toward cheaper distant geometry, but actual selected LOD, transition quality and GPU benefit remain unverified. All-LOD bounds match the exported source within the existing tolerance. World route clearance must be recalculated before a changed assignment.

## Native correspondence and persistence

Four MCP readbacks cover MeshDescription positions/UV0/UV1 and public rendered positions/normals/UV0. Positions and UVs match exactly. Rendered normal component error is at most **0.00393698**, within the unchanged 0.02 limit. Every source/render triangle, winding and rendered material role matches; rendered UV1 and tangent buffers are not exposed by this reader.

The initial verifier incorrectly treated per-LOD polygon group IDs as global mesh material slots. Distant LODs omit the old needle role, so their groups compact to 0–3 while rendered slots are 0,1,3,4. The correction joins every native source triangle to its independently read rendered triangle, requires a one-to-one group/section mapping, then verifies source UVs and roles. The original rendered-role checks already passed. No native asset changed and no correspondence tolerance was relaxed. Original verifier and diagnosis are retained.

Fresh editor 34420 observes the saved world, textures, shader/LOD facts, clean packages and no external saved candidate referencers. Its first texture-size check ran the compilation barrier before loading the textures and saw Unreal's 32-pixel fallback. The checker now loads all three textures before draining compilation; the retry sees the expected 4K assets. The failed receipt and exact previous helper are retained; no textures were changed. The first transient pin check also expected an empty interpolator pin name; native reflection reports `VS`/`PS`. The unambiguous first-input connection compiled successfully.

Editor 38424 closed normally at 04:14:48 Sydney; 34420 closed normally at 04:17:39. All 1,220 saved package bytes and six unrelated files are preserved after exit. The map SHA256 remains `ce59929e94abd6d75c6d522613bdaae9df62fb5e2c117785a2f5b0435037cf43`. Candidate mesh SHA256 is `f941a43c04681344caa221d7317595821b3c53e1d1f83cb4f256c39fbd56910c`.

## Next work

`pine_cluster_native.json` is **PREPARED_UNASSIGNED** with five saved package pins. New import/material mutations are refused. Do not repeat successful source/import/correspondence/persistence work unchanged. The new serial MCP `prepare_pine_cluster_assets` can read `AUDIT` if a changed concern justifies it.

Prepare a bounded extension of the existing 64-tree trial for its remaining **third** visual cycle. Inspect first, preserve the saved partial, original poses/heights and other observed fields, and verify transformed dock/departure bounds. Its old four-role guards do not cover this five-role candidate. Capture matched near/far/aerial/player views and moving transitions; compare changed-group GPU cost against the [previous 80 m controls](../2026-09-08-pine-motion/README.md). Save only a visible improvement with acceptable cost. Otherwise restore the saved partial, park this trial 3/3 and advance independent shore/pier/aircraft finishing. Do not expand the forest or reset EF3/EF4/EF10 caps.

AAA graphics, actual per-instance LOD, normal-shader pixels, continuous stereo transitions, native 90 Hz, the current combined package and full PSVR2 journey remain open. Static asset checks do not pass those gates. `index.json` hashes the exact MCP receipts, source versions, readbacks, process logs and preservation evidence in `evidence.zip`.
