# Foliage cycle2: measured bounds correction and fixed recovery

This is source preparation for root-owned Unreal MCP execution. No cycle2 editor call, new import, placement, visual or performance acceptance has run in A. The original cycle1 receipt remains `FAIL`.

## Measured cause

Cycle1 PID10408 stopped at `SM_Veg_broadleaf_rim_04`, LOD1, after the pilot and 15 new derivatives had been saved. The failed receipt is `gates/foliage-rollout/foliage-rollout-import-1/receipt.json`, SHA256 `cccecbbeafe5236960a1c296e9fa9bc038193f62d0f9983234258e4534dda27b`. Root archived 462 raw/source payloads under `../partial-import-1`; its manifest SHA256 is `74ff0f6627fd8e253be8486308ee8208bb213375bcd6d2a25b8af845f8b46e67`.

The frozen FBX has 1,979 control points, of which 1,975 are referenced by its 2,351 triangles. Four unused points remain after source simplification. An unused extremal point raises the all-point Z maximum to **516.0077514648438 cm**; the actual triangles reach **512.8085327148438 cm**. Native source and render AABBs equal the triangle-referenced bounds on every axis. The 3.19921875 cm difference is a measurement-contract error, not lost geometry or an axis/unit defect.

The exact failed stream is `unreal/SeaplaneVR/Saved/FoliagePilot/foliage-rollout-import-1-16-lod1/derivative_SM_Veg_broadleaf_rim_04_LOD1.bin`, SHA256 `23b17d2ab06e63bdcab54261db4c99754afdac7048a3133e23b9c3a5e7b8568f`. Both streams pass the existing full triangle/corner/topology/winding/normal/color comparison, with maximum nearest position error 6.5123e-14 cm. The exception happened before the named-slot check, so this does not independently establish that failed row's final material, build or saved state.

Source identities: lower FBX SHA256 `6c007299548a36abc0a0b3a809dcadb45f20e8f2e0571d4dff7701033edbaec2`; serialized NPZ SHA256 `03d69d27c696b7db208f4db4f8fad3b0e9b6588c96f3bc3d135210956d0de85d`. `make_contract.py::array_facts` measured all control points; `import_foliage_rollout.py::collect` compared that result with the native triangle-corner stream.

All 63 lower LODs were checked. Seventeen LOD1 sources contain unused points; this is the only LOD whose visible bounds differ. The existing `verify_row` also passes on all 16 saved derivatives: 96 lower-LOD source/render comparisons, named per-triangle membership, saved package hashes and original-to-clone LOD0 preservation. These measured host checks are recorded in `host-controls.json`; they do not promote the failed batch or establish fresh-process persistence.

## Correction

`make_foliage_triangle_bounds.py` derives the separately pinned `triangle-bounds.json` from the existing 63 NPZs. It records all-point and triangle-point bounds, triangle counts, unused-point counts and topology/source hashes. The frozen plan hash, every FBX/NPZ/placement byte and existing asset metadata remain unchanged. The collector compares visible native corners against triangle-referenced source points at the same **0.02 cm** tolerance. The original conservative all-LOD bounds union and extension policy are retained.

The source/readback comparison still checks every triangle, winding, normal, default color and material identity. The host controls reproduce the supplement, accept an unused extremal point, reject a real 0.021 cm triangle-extent error, reject invalid/empty topology, and reject missing/substituted/promoted partial rows.

## Root execution order

1. Close failed PID10408 without saving its unsaved rim04 duplicate. Open a fresh clean editor on the unchanged production map. There must be exactly the saved 16 derivative packages/registry paths, with all hashes matching the preserved receipt. No target is deleted, overwritten or repaired in place.
2. Integrate this source and register `RECOVER` as one more allowed mode on the existing fixed foliage rollout MCP wrapper. Include `foliage_rollout_recovery.py` and the bounds supplement in wrapper source/input bindings; preserve existing wrapper receipt validation. Refresh the toolset/client as required. No C++ change or build is required by this patch.
3. Run the host prefix verifier once, creating a separate new result:

```powershell
python -B scripts/game/verify_foliage_rollout.py --partial --receipt gates/foliage-rollout/foliage-rollout-import-1/receipt.json
```

It writes `partial-host-verification.json`, requiring exact raw/archive identities and full saved16 correspondence. It leaves the failed receipt unchanged.

4. Through the existing Unreal MCP wrapper call `RECOVER`, a fresh run ID such as `foliage-rollout-recover-2`, and `previous_run_id=foliage-rollout-import-1`. The recipe requires the bound partial host result, a different PID, a clean scene, the exact saved16 inventory and unchanged production actor/component/content state. It first audits all 16 derivatives without asset mutation. Only after that prefix succeeds does it create the five absent targets: rim04, rim05, small_tree00, small_tree01 and small_tree02. Each receives the same reviewed import/LOD/readback/save sequence. A failure preserves a new partial receipt; there is no generalized append, delete or overwrite path.
5. Run the ordinary host verifier against the recovery receipt. It requires all 21 individual rows, the exact audit16/import5 split, retained saved16 hashes, preserved recovery evidence and full lower-LOD correspondence.
6. Open one more fresh editor, call ordinary `AUDIT` with the recovery run as predecessor, then run the ordinary host verifier. This checks every saved derivative again with exact hashes and a different PID. The resulting normal all21 AUDIT remains compatible with the separate HISM placement preflight.

Keep source/DLL/content frozen through these operations. An unsupported additional partial state requires another reviewed recovery decision; this source never guesses which existing package may be overwritten. Current foliage color, canopy appearance, LOD transitions, HISM visibility and PSVR2 cost remain unmeasured.
