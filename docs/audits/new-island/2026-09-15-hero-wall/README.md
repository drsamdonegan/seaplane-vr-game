# Complete rear cliff study — 2026-09-15

NI-AAA / AAA-03 advanced through five saved Blender sources and a reversible Unreal comparison. The user-approved replacement of all 822 plants remains saved in the accepted game. The cliff study is **not retained**: it improves connected bedding and the upper shoulder, but the shelves still repeat too continuously and close edges remain coarse. This is progress with a specific visual finding, not AAA acceptance.

The accepted map remains `77b3bdf87843677445d481ddfaec8e445bdd762433f454182ee4e8437c1b9386`, terrain massing-v025, canopy-v018, SurfaceV7 and WaterV5. No new playable package, motion/performance result or user visual approval is claimed. The public launcher still selects the old lagoon-ripples1-1 package. All editor owners closed after exact restoration.

## Source progression

Only Sectors07/08 were reshaped, over approximately58.6m of the rear wall. Each retains33930vertices/67856triangles; total terrain remains1351828triangles. Front rows5–132 were redistributed up to the actual rim, replacing the coarse upper shoulder quad. Shared edges and the other16terrain meshes remain exact. The protected arch and beach geometry are unchanged.

- V1: explicit26unequal beds,9terminating fractures and3broad outsets. The clay view was smooth and ribbed, with aliased lip edges.
- V2: rows follow bed profile samples. Fine displacement comes from the existing CC0 RockFace02 geometry. The49601ray samples had633misses; a44226sample rectangle with no misses was cropped, not inpainted. The macro-detrended relief field is blended across mirrored patches.
- V3: lateral bed exposure and measured boundary variation. Initial boundary offsets inverted15thin rows. The saved source limits offsets to20%of adjacent bed thickness and asserts strictly increasing height before mutation. This fixes ordering but does not remove the repeated shelf character.
- V4: identical visible terrain toV3, with12plant translations onto supported surfaces. IDs51,131,154,166,192,274,482,489,513,560,565,626; all other810poses and all822model families/geometry are unchanged. The search retained minimum height14m, normalZ0.56, root relief0.6m, root sink0.12m, spacing0.59 and protected prisms. It removed an invented old-height preference that prevented supported ledges from being considered. Largest downward moves: small plant565≈12m, tree131≈7.345m and plant274≈5.319m. These were source/native checked and visibly reviewed, but are not saved to the accepted map.
- V4 independent finite crossing review reported98/126crossings at end caps. The inherited cap triangulation no longer fit the moved front boundary.
- V5: retessellates both side caps of both sectors,232triangles each, preserving everyV4vertex and all non-cap faces. Closed, consistently wound, positive volume, no zero-area triangles. Finite-crossing review reports no proper intersections;8588common-position comparisons are exact. This is a bounded geometric check, excluding shared-vertex neighbours and coplanar containment, not a complete intersection theorem.

V5source SHA256: `09651746c48dfc76abc068f18c559826eceda8e80c5bf0c4d866301fbef1cc6d`.
Independent source review confirms838unchanged object geometries/UV/sharp flags/materials,828unchanged object poses,12declared translations and822five-point supports. Custom corner normals were not separately hashed. All840objects were saved/reopened. The full lineage, executed scripts/configs and file hashes are preserved in the source directories and manifest.

## Unreal comparison

The pilot imported only the two changed meshes into `HeroWall_V5`; six new assets are saved there and unbound. Each imported mesh has exactly67856triangles and zero position error against source. Existing SurfaceV7 component materials were used throughout. The accepted world was inspected before mutation.

Immediate verification after HISM translations initially found one group's lower bounds stale by≈83cm. A separate editor call checked the settled preview and passed the unchanged bounds predicate. No culling or bounds threshold was relaxed. The helper now separates APPLY from CHECK, so the engine can update between calls. The final separation was syntax/structure checked; the archived preceding helper executed the successful deferred CHECK. Both versions are included in raw evidence.

Settled native qualification passed:822instance poses/ground contacts/settings/bounds/spatial queries,7clear route sweeps,32cliff contacts(maximum error0.001721cm),16jetty contacts,529home actors and1697protected packages. The whole-world comparison allows exactly two mesh bindings and12specified instance translations. All other observed world data and existing saved packages remain exact. These are static editor checks, not played flight or headset performance; the editor jetty record reports water_valid=false and makes no runtime-water assertion.

Three matched1280×900native views were inspected: inner wall, close rock and aerial. Cameras, materials and the session renderer were unchanged. The screenshots show more continuous horizontal bedding and a less bare shoulder, but persistent closely spaced shelves, angular chipped edges and a transition into the surrounding old cliff. The broad circular bowl and pale sparse shoulders elsewhere remain visible. The native aerial includes the island; the40mm Blender support view with the same label was narrower and is not a matched native camera.

| View | Accepted | Candidate |
|---|---|---|
| Inner wall | [Before](before-inner.png) | [After](after-inner.png) |
| Close rock | [Before](before-detail.png) | [After](after-detail.png) |
| Aerial | [Before](before-aerial.png) | [After](after-aerial.png) |

The preview was restored by reloading the saved map in a separate call with no retained UObject wrappers. Whole-world observations, all package hashes and map SHA match the saved state; all822canonical plant controls passed again. Blender had already reopened the accepted canopy source before closing. Unreal then closed cleanly. No live handle remains.

## Next action

Resume the full-face approach in a fresh source revision. First break the continuous projected shelf lips: use a few dominant ledges, taper individual bed outcrops laterally to true zero within the face, and let subdued beds recede behind broader fractured masses. Preserve the coherent bedding direction. Do not simply widen a local patch blend or add another layer of noise. Compare this one geometry change withV5 at the same cameras before fine-edge smoothing. The next independent defect is harsh triangular fine relief; diagnose its displacement amplitude/crease treatment after the shelf hierarchy is improved. Avoid tiling whole scan panels, unsupported plant-protection columns and near-coincident Boolean joins.

Retain the strict row-order guard, actual-boundary cap tessellation, shared-edge/outside preservation, five-point root checks and explicit source/native verification. Source revisions must propagate all changed plant supports. Use a separate APPLY then CHECK before judging native pixels. Qualify a visually stronger candidate in motion/cost before retention. V25/canopyv18 stay canonical; massingV28 remains unused.

## Reproduction and storage

`author_new_island_hero_wall.py` is the originalV1entry; per-version author/config/reprojection/cap/export scripts are authoritative for later stages. Native pilot routing is `ART_ROCK_PATCH_HERO_{INSPECT,IMPORT,APPLY,CHECK,VIEW_INNER,VIEW_DETAIL,VIEW_AERIAL,RESTORE}` through serial NewIslandTools. `new_island_canopy_placement.verify_rows` shares the original native checks with a caller-validated candidate manifest; ordinary `verify` still validates the canonical source first. Its check body is byte-equivalent after newline normalization.

All new source/native/audit payloads are in freshDjunctions. C remains full; no caches or archives were removed/moved. A C-space write failure while extending the shared verifier was recovered from its exact backup; the final file usesLF and fits its old allocation. The art dispatcher was never changed; its candidate route edits failed a prewrite size check. The small existing rock-patch dispatcher now routes this bounded hero pilot. No C++ or Blueprint changes.

Raw source attempts, native receipts, helper snapshots and launch/close records are in raw.zip with per-file hashes. `manifest.json` pins the raw archive, comparisons and source/native assets. The scoped commit proof lives in `D:/SeaplaneVR-Authoring/new-island/aaa03-hero-wall-checkpoint-1/head-verification.json`. Preserve unrelated dirty scripts and FileOpenOrder logs. Goal remains active.


## Git repair awaiting approval

The74-file candidate checkpoint was staged and verified, but **not committed**. C: is full. Its original2054856-byte index has three exact copies onD. A compressed rebuild and fallback restoration both failed for lack of space; C `.git/index` is currently zero bytes. This affects normal Git status/commit tooling. The saved game and all822replacement plants are unchanged. Do not use the default index until restored.

The complete metadata copy at `D:/SeaplaneVR-Authoring/git-storage/seaplane-vr-game-metadata` contains the exact original index and HEAD5eb0cad66ec98965585b3980181ac5200fad1e8d. Existing object/LFS store targets remain. A failed folder move partially relocated small metadata and three LFS files; those were restored and SHA-checked. The remaining recovery folder contains only empty directories. No directory redirection was activated.

Automatic approval review rejected replacing the copied C metadata with a junction toD, reporting only "blocked by policy". That rejected command did not execute. The user has been asked to approve the concrete Git metadata repair or free C space first. Do not repeat the rejected action without explicit approval. [git-repair-state.json](git-repair-state.json) contains exact backups, hashes, failure/rollback status and both recovery paths. No final commit proof exists; the earlier staged proof predates these repair notices and must be refreshed. The art goal remains active.
