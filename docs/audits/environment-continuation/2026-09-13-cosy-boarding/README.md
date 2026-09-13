# Resized lagoon: live movement and boarding correction

The renewed user-authorized Unreal launch succeeded. Fresh editors 17500 and 8512 reproduced the saved cosy lagoon, ShoreWash_V1 and CosyBeach_V1. All five fresh views were inspected. No saved scene assets were changed during this continuation.

Actual PIE movement exposed a runtime regression missed by the previous startup capture: the gangway still pinned the old berth translation (-2389.5cm), while the saved reduced-lagoon assembly had moved to -4383.375cm. Boarding correctly refused the inconsistent binding. The layout header now uses the current berth translation; the native and host spawn expectations use the measured saved spawn height. No flight, input mapping, cockpit, overlay or physics implementation was changed.

The editor build passed in 408.10 seconds. The two focused GangwayMath and MooringBinding automation tests passed in cycle 2; all 46 package-checker selftests passed. In rebuilt editor 8512, the native gangway reports BOARD and valid dock access. The real PIE character resumed, walked 37.3m along the pier, approached the aircraft, boarded, confirmed sitting, exited onto the pier, and walked back to the beach. Final state is ON_FOOT / MOVE_WALKING at [3581.640772, -18992.134678, 213.912625]. Actual Slate screenshots show the pier, seated view and returned beach without the removed product overlay.

The review helper supplies ordinary native movement input and calls existing journey actions. It does not teleport, bypass focus, change collision/physics or save PIE. An initial diagonal approach cut the water-side corner of the L-shaped pier and lost walking support; that failure is retained. The successful repeated journey follows the deck centreline before turning. This does not claim the water-side corner is walkable.

Final clean close cosyjourney1-final-play-close-1 verified the saved world and all 1693 packages remained unchanged after PIE. Evidence includes the failure, successful native action/movement receipts, focused tests, fresh audits and actual rendered images. Original detailed receipts remain under D:/SeaplaneVR-Authoring/environment-gates/native.

The previous cosy-shore1-1 package contains the obsolete runtime berth pin. A replacement package is required before this fix is delivered. The executable hash must change for the layout fix; requiring the old executable hash would preserve the defect. Preserve the unchanged controls sources and demonstrate the replacement's source/cook/archive identity instead.

The packaged-startup capture now requires a native initial BOARD gangway state and one possessed explorer/independent aircraft, and rejects the stale pinned-binding fault. The retained cosy-shore1-startup-1 log fails that gate as expected. This checks actual native startup behavior; a screenshot and zero exit code alone no longer count as a successful capture contract.

This is desktop native PIE traversal and boarding evidence, not a full packaged flight journey or new headset measurement. Physical PSVR2 acceptance remains user-reported. User-accepted cliffs are preserved. Full AAA environment completion is not claimed.

## Delivered package

cosy-shore2-1 replaces the faulty cosy-shore1-1 selection in both main and playtest launchers. BuildCookRun completed successfully in 467.45 seconds from runtime source commit 993d79cf. Archive: D:/SeaplaneVR-Builds/cosy-shore2-1/archive/Windows. Strict post-startup source/cook/stage/archive verification passed: 51 files, 2,522,076,933 bytes, 1595 cooked packages. All 1693 saved native packages remain exact. Current ShoreWash/CosyBeach graphs, the compact offshore mesh and their bathymetry texture are cooked.

Fresh packaged process 11124 exited 0. Its native startup reports one possessed explorer/independent aircraft, initial gangway BOARD, and no stale binding fault. The diagnostic-camera screenshot was inspected; its debug text is diagnostic UI, not a reintroduced product overlay. Actual normal PIE screenshots above establish the unobscured player view. Executable SHA256 is ddef6a68c70a03354e2f2b5b50059bcb5fd58ab0d4a2d9bb66e6fe686616ea99. Comparing both build input inventories found exactly three changed files: the layout header, native spawn observer and host spawn checker; all other runtime, controls, config and content inputs are unchanged.

The first supplementary asset-presence check incorrectly expected the unbound LagoonCosyWater_V2 predecessor in the cook. Its graph was duplicated into the bound ShoreWash_V1 parent by build_shore_wash.py. The corrected check explicitly requires the current bound parent/instance and actual LagoonDepthWater_V1 bathymetry texture; the failed expectation is retained in the evidence. No content or strict provenance check was weakened or edited to pass.

Both launcher DryRun receipts retain density 0.7 and MSAA 4. All owned editor/game/build processes closed after validation; GPU is free. packaged-evidence.zip preserves build, startup, strict checks, source comparison, launcher receipts and the actual packaged image. Broader environmental fidelity and a new complete packaged flight review remain unproven; do not turn this scoped shoreline/boarding delivery into an overall AAA claim.
