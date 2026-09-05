# Bounded foliage rollout source

**Cycle2 recovery:** native cycle1 saved the pilot plus15 derivatives, then stopped on rim04 LOD1 because historical bounds included an unused extremal FBX control point. The exact triangle stream is intact. See [cycle-2/README.md](cycle-2/README.md) for measured evidence, the unchanged-tolerance correction, and the fixed saved16-audit/remaining5 recovery. The original source-stage notes below are retained as history; cycle2 execution remains pending.

This is prepared source for Unreal MCP execution by the main project owner. It has not imported the remaining 20 prototypes or placed foliage. Geometry and placements are unchanged from the frozen source plan `8f6f37e54a2f49141164ec57b94a68dd667d16fb6ebd6ada723b19752ecb6150`.

The first prototype, `SM_Veg_broadleaf_a_00`, has actual root-owned native import and fresh-editor correspondence evidence, PIDs 32432 and 35168. Its accepted `.uasset` SHA-256 is `d7fd195aee6a172a9d521d8e862b80196c154d8eb0f48714dee61b363ffecf8f`. `foliage_rollout_profile.py` pins both receipts and both host results under `gates/foliage-pilot/foliage-pilot-{import-1,fresh-audit-1}/`. These historical raw receipts stay immutable; their older DLL/source bindings are not rewritten to the rollout build.

## Exact scope and order

The ordered prototype names are `SM_Veg_broadleaf_a_00`–`05`, `SM_Veg_broadleaf_b_00`–`05`, `SM_Veg_broadleaf_rim_00`–`05`, and `SM_Veg_small_tree_00`–`02`. Original packages remain under `/Game/Generated/Island/Foliage/`; derivatives remain under `/Game/SeaplaneVR/Island/FoliageRuntime_V1/`. No original reimport, material authoring or geometry generation occurs.

1. Root completes the corrected dedicated collector build and editor restart. The old 107-asset navigation collector stays byte-for-byte unchanged. See `native/README.md` for the build11 shadowing correction and source-only patch.
2. Execute fixed batch `PREFLIGHT` in the clean production editor. Require only the exact accepted pilot derivative on disk/in the registry; inspect all 21 originals, source hashes, slots, LODs and native bounds. Any partial previous batch is preserved and refused.
3. Execute fixed batch `IMPORT` with that preflight run ID. It first verifies the accepted pilot read-only, then imports exactly the remaining 20 prototypes in frozen order. Each uses the actual pilot's clone/import-data ownership, transient Interchange pipeline and sequential custom LOD1–3 path. It performs native collection on every lower LOD and compares original/clone LOD0 after every addition, then applies named material defaults, screen sizes and minimal bounds extensions and explicitly saves. Earlier saved derivatives are hash checked after every row. The operation stops at the first failure and writes partial per-row evidence; it never overwrites or cleans a partial target.
4. Run `verify_foliage_rollout.py` on the import receipt. Every prototype's final source/render triangles, positions, serialized normals, colors and oriented per-triangle material assignments are independently compared. LOD0 must equal that prototype's original native stream; aggregate counts cannot substitute for correspondence.
5. Open one fresh editor process, execute fixed `AUDIT` with the import run ID, and run the host verifier again. This collects and verifies all 21 saved derivatives individually. Twenty separate editor restarts are unnecessary. The audit requires identical saved bytes, prior host proof, source identities and a different PID.
6. Only after all 21 pass, execute the separate placement `PREFLIGHT` → `APPLY` → fresh-process `AUDIT` sequence described below. Inspect actual HISM scene views and LOD transitions afterward; source or native readback does not establish appearance or performance.

The batch's before/after checks preserve every existing content package, full observable actor/component state (including cockpit material overrides), world defaults, supplemental lighting state, selection and all original import pipelines. Exact new registry/file inventory is 20 derivative `.uasset` files. It does not save the map.

## MCP wrapper contract

Root registers fixed reviewed operations through the existing standard toolset. No arbitrary Python, asset path, source filename or prototype-list parameter is introduced. Each wrapper runs the named source with `run_name="__seaplane_mcp_builder__"` and reads its fixed receipt. Local helper imports use explicit sibling paths, so the toolset need not modify `sys.path`.

For `import_foliage_rollout.py`:

- `SEAPLANE_FOLIAGE_ROLLOUT_MODE`: exactly `PREFLIGHT`, `IMPORT` or `AUDIT`.
- `SEAPLANE_FOLIAGE_ROLLOUT_RUN_ID`: fresh safe ID, 1–40 characters.
- `SEAPLANE_FOLIAGE_ROLLOUT_PREVIOUS_RUN_ID`: absent for preflight; previous preflight/import run for import/audit.
- Receipt: `gates/foliage-rollout/<run_id>/receipt.json`.
- Bind the five new Python files, reused pilot/import/correspondence/scene helpers, corrected native profile and actual dedicated source/DLL, frozen plan/CSV/FBX/NPZ inputs and the four historical pilot proof files. The recipe independently records these identities.

Host verification:

```powershell
python -B scripts/game/verify_foliage_rollout.py --receipt gates/foliage-rollout/<run_id>/receipt.json
```

It writes a fresh `host-verification.json` beside that receipt. A failed native collection or missing host result is never an import pass. Host verification must finish while the bound source/DLL/content bytes still match; archive its result before later unrelated changes.

## Separate 21-HISM placement

`place_foliage_rollout.py` creates exactly 21 retained `BP_VegHISM` actors with labels `NAV_Veg_<prototype>` and one tag each, `navruntime:foliage:<prototype>`. It uses all 18,367 frozen CSV rows in order, physical scale 1, source-metre position `(100x,-100y,100z)` and quaternion `(-qx,qy,-qz,qw)`. No old-world HISM or scatter transforms are reused. Original geometry, masks and material packages stay unchanged.

Preflight requires the successful **fresh production aircraft-surfaces AUDIT**, including its exact receipt hash and saved map hash, so the later ten exterior material overrides form the baseline. The audit schema is `production-aircraft-surfaces-v1`, result `FRESH_TEN_OVERRIDES_VERIFIED`; missing, failed, nonfresh or wrong-map proof stops before mutation. Root supplies the real run/hash after that operation succeeds. No placeholder pass or invented map identity is present in this source.

The placement wrapper sets:

- `SEAPLANE_FOLIAGE_PLACEMENT_MODE`: `PREFLIGHT`, `APPLY` or `AUDIT`.
- `SEAPLANE_FOLIAGE_PLACEMENT_RUN_ID` and `SEAPLANE_FOLIAGE_PLACEMENT_PREVIOUS_RUN_ID`, following the same fresh-ID/ordered-stage rule.
- `SEAPLANE_FOLIAGE_PLACEMENT_MESH_AUDIT_RUN_ID`: successful all21 fresh mesh audit with host proof.
- `SEAPLANE_FOLIAGE_PLACEMENT_SCENE_AUDIT_RUN_ID` and `SEAPLANE_FOLIAGE_PLACEMENT_SCENE_AUDIT_SHA256`: exact successful surface baseline.
- Receipt: `gates/foliage-placement/<run_id>/receipt.json`.

Before execution, root adds the following exact `foliage_runtime_v1` object to canonical `scripts/game/game_tunables.json`. The placement recipe requires it and hashes the complete file. These are retained starting values, not measured VR tuning:

```json
{"screen_sizes":[1,0.15,0.05,0.01],"start_cull_distance_cm":0,"end_cull_distance_cm":150000,"collision_profile":"NoCollision","cast_shadow":true,"scale":[1,1,1],"instancing_seed":42173}
```

Actor/component transforms must remain identity. After instance addition, the recipe assigns/readbacks the exact named bark/leaf mapping, noncolliding/no-overlap/no-weld/non-simulating state, Movable mobility, shadows and hard cull settings. The inherited density-scaling flag is untouched: its bare UPROPERTY is not an authorable Python editor field. Actual built and built-render counts must both equal the source count, so dropped instances cannot pass the current readback. All native transforms are compared with source positions within 0.02 cm, rotations within 0.001 degrees up to quaternion sign, and unit scale. Every completed HISM tree must pass the dedicated native registration/count/extended-bound check; missing asynchronous readiness stops rather than accepting empty bounds.

The before stage is exactly 266 editable + 7 supplemental actors; after placement, 287 + 7. Existing actors, component references/material overrides/transforms, world defaults and supplemental state remain equal through the current `assign_production_cockpit.observe` / `make_navigation_scene` helpers. Only new actors receive native registration proof; the older generic observation exposes `registered=None`, so this is not a claim to have measured registration on every old component.

APPLY preserves one exact `before.umap`, saves the current level explicitly after all row/scene checks and leaves reload to the fresh-process AUDIT. No live Package wrapper survives an in-process reload because this recipe does not reload the map. Fresh AUDIT verifies the exact actor identities and all 18,367 transforms/settings/materials/tree bounds again, with unchanged saved map and content packages. A partial failure is preserved, not automatically appended to or deleted; root must inspect and use an explicit recovery step before retrying.

## Visual and performance limits

Root's actual pilot asset thumbnail was inspected: gray faceted foliage clumps and gray trunk, without a green canopy read. Native material-slot inspection confirms the existing custom `MI_Leaves_Mid` and `MI_Bark_Island`; a legacy-FBX-parent explanation is unsupported for this tree. A thumbnail does not establish actual HISM scene color. The pipeline deliberately preserves these material bytes and requires normal in-world review after placement. The lower FBXs have no authored vertex-color layers; a vertex-color-only recoloring assumption would be wrong.

LOD0 uniform visibility remains **98,803,764 triangle instances** for this source placement; corresponding uniform LOD1/2/3 totals are 40,647,119 / 26,213,522 / 5,645,172. These are source workload estimates, not draw calls, actual visibility or GPU time. LOD3 has a coarse solid crown and is reserved for the retained 1% screen-size starting point. No accepted impostor, leaf fade, shadow-distance cap, green canopy quality, AAA finish or PSVR2 performance result is established here.

## Host controls

`python -B scripts/game/foliage_rollout_selftest.py --support-root C:/Users/User/Desktop/seaplane-vr-game` runs in A without an Unreal API. It checks all frozen arrays/poses, synthetic native correspondence, exact whitelist/path negatives, scale/reflection/quaternion/digest errors, successful/failed surface baseline shapes, and full-scene/cockpit preservation negatives. See `host-controls.json` for the final count and exact source hashes. The native patch has separate host application/hash controls. Neither control set is an engine execution or performance pass.
