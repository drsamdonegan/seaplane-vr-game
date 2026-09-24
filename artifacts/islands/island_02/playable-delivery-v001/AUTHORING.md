# Cove delivery and reflection repair

Current native authority is reflection-manifest.json. Current selected archive is
D:/SeaplaneVR-Builds/new-island-cove-reflections-1/archive/Windows. The following promotion
evidence describes the first, pre-reflection build; the completed repair is recorded below.

This revision promotes the saved CoveIntegration01 scene into the production Journey
map. It does not regenerate terrain, foliage, aircraft, input, collision or jetty systems.
Its Blender source remains cove-integration-v001/DriftwoodCove_CoveIntegration.blend.

The official serial Unreal MCP helper is native-pilot.py, routed through
scripts/game/new_island_rock_patch_native.py as ART_ROCK_PATCH_COVE_DELIVERY1_. OPEN inspected
the complete reviewed map and extra surface/HISM settings. PROMOTE saved it to the
canonical Journey map and reopened it; the complete scene matched after path normalization.
Every light, caustic, beach scalar and canopy custom-data/LOD/velocity value also matched.
No C++ or Blueprint changes were required. The editor then closed cleanly.

- Initial promoted map SHA256: c64d08ea1d7c6c0325b61423e9644bb68fe909e0261bb932cb44569e83feca0d.
- Reviewed map SHA256: effd2d23784668e01e3710d4b8a536e4542e381d2edb61e5551799324204a6b6.
- Source SHA256: b750560d41cbcd5cb5bcc47c9210744603e073801ac02af389102cd914566b7d.
- Original production rollback: JourneyBeforeCoveIntegration.umap.rollback,
  cc4247d59d88dc66250384b1c9ede7dadb7f3549a4b2ee64668ca9acf9df6ae1.
- Exact promoted scene: 584 actors, 21 canopy groups, 1,162 plants.

Build new-island-cove-integrated-1 used the existing owned PackageWin64 workflow with
loose cook evidence, D-backed output/cache/temp, Development D3D11/SM5, and nine required
maps. Native build exited zero. Full source, cook, IoStore response, stage and archive
verification passed and was repeated after the runtime review. The immutable archive is
D:/SeaplaneVR-Builds/new-island-cove-integrated-1/archive/Windows. Prior archive retained.
Package receipt SHA256: 467d719423c199ec9a65ca58033b070b0d488f9873cd0fbf9fbab1dde74378eb.
verify-cook.py checks direct island mesh/material/caustic dependencies and source counts;
this does not enumerate instances inside the running packaged world.

Packaged home startup verified one possessed explorer, one independent aircraft and the
initial boarding ramp. The existing foreground-sensitive observer was not repeated as an
offscreen test. No normal controls, flight, taxi, headset or final visual acceptance claimed.

prepare-runtime.py and capture-runtime.ps1 use installed engine console functionality to
move only DebugCameraController's spectator. Engine Controller.h declares the reflected
SetInitialLocationAndRotation; PlayerController.cpp updates its spectator, not the original
player. Eight native call receipts and all CSV View/Pos/Forward values verify the poses.
ToggleDisplay hides only debug-camera text between paired images. Reflection warnings remain
visible and were not suppressed. All rendering uses ordinary packaged assets/settings.

runtime-cove-review-2 exited zero, with eight image pairs and eight complete 600-frame CSVs.
summarize-runtime.py validates actual poses, resolution, finite metrics and finalized CSVs.
UE can append statistic columns during capture; the final header is authoritative, its prefix
must match the initial header, and all reported fields must exist in all rows. No missing
measurement is replaced with zero. Metrics are monoscopic diagnostic observations, not VR
or route acceptance. Deferred commands/profiling can affect CPU/frame times.

Failed attempts are retained: initial macro path lacked the Binaries substring required by
UE ExecMacro; it was cancelled before retry. The first eight-view run finalized pixels/CSVs
but accumulated extensive profiler display logging at shutdown and was cancelled. The
second suppresses only LogCsvProfiler display verbosity, retaining CSVs and camera logs,
and exits normally. Do not repeat the noisy method or reuse failed runs as clean-exit proof.

Both existing local PSVR2 launcher selectors now select the current art review build;
launcher-selection.json retains their exact previous content and hashes. The preceding
lagoon-ripples1-1 archive remains intact. Launcher dry-run verified the target without
launching a headset session. All seven unrelated tracked edits were preserved byte-exact;
only this build's generated FileOpenOrder changes were restored from inspected backups.

The subsequent reflection repair is complete. INSPECT_REFLECTION and REFLECTION_STATUS
inspected the exact promoted scene and existing SphereReflectionCapture. The official
SlateInspector observed Build > Build Reflection Captures and clicked its native action.
Only the canonical map and BuiltData became dirty. No full lighting build or screen-warning
suppression was used. Current map SHA256 is
bd49d0d86c0bfba43d16bb74433b0c79d0951189af368c38e21bd3fac45bd57f; BuiltData SHA256 is
148e438ff455bf0e38e27abe7cba44cdf4364ba0e2d22675b210fd6b03b11589.

Both packages saved, then the first editor crashed on reload: FPyReferenceCollector held
the old UPackage through the helper's dirty-package list. SAVE_REFLECTION now saves and
returns without reloading. OPEN_SAVED_REFLECTION verifies the saved candidate in a fresh
editor; it passed all hashes and full authored world/extra-field comparisons. The fresh
editor closed before packaging. Keep the failed executed helper and crash log for diagnosis.
The engine CustomDepthWorldUnits debug-view shader also logged a D3D11 compile error/fallback
during reflection building. This was not an authored material/Blueprint change; the separate
new package build, clean-log checks and native rendered review passed. Do not claim the
original editor session or every shader compiled cleanly.

Build new-island-cove-reflections-1 and runtime-cove-reflection-review-1 passed. Its package
receipt SHA256 is 1dbc1cc4bb433a37ee21856b5f36d86686d2ebe18316da12b8f2c921bff31825.
reverify-reflection-package.py checked the full current inventory after the eight-view
runtime exited zero. verify-cook.py verifies the current BuiltData and island dependencies.
verify-runtime-startup.py verified the normal initial player/aircraft/ramp contract from
the log before diagnostic camera work; this is not a foreground/control check.

The new eight views show no reflection warning and deeper turquoise water at the arch/beach
where the former capture had a pale band. The hard water shadow boundary, sea/lagoon join
and patterned ripples remain. Captures have the same verified poses/resolution; animated
water phase differs. GPU median changes are small, with three views still above11.1ms;
this is neither a statistical speedup nor stereo acceptance. Current raw evidence is in
reflection-build-runtime-evidence.zip; the first evidence ZIP remains the historical baseline.

select-reflection-build.py changed only packaged_build in both existing local PSVR2
machine configs from integrated-1 to reflections-1 after source/archive/runtime/startup
verification. launcher-reflection-selection.json retains exact old bytes/hashes, and a
new launcher dry-run verifies the selected archive. verify-preservation.py distinguishes
261 unchanged protected files and two authorized selector updates; all seven unrelated
tracked edits remain byte-exact. The canonical map/BuiltData are intentional changes.

Next inspect and trial destination-only water changes against this saved current baseline,
then measure base/shadow costs and review the ordinary flight/arch/jetty route. Do not
repeat the completed promotion, tree replacement/root repair or reflection build.

The audit in docs/audits/new-island/2026-09-19-playable-delivery owns image/CSV/build evidence.
This is a PROGRESS checkpoint. NI-AAA remains active; final played arrival and user review,
stereo performance, water in motion, leaf-card appearance and close barrel facets remain.
