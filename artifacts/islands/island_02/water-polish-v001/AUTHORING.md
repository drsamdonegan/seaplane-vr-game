# WaterPolish01 / 02

This pass retains the accepted 584-actor production cove, 1,162 plants, pale beach,
camp, barrel jetty, lights and reflection data. It changes one GEN_Sea material slot.
The original water assets and before-map rollback are retained. No C++, Blueprint,
Blender geometry, collision, controls, aircraft or physical water-provider changes.

Material01 duplicates the current LagoonLight01 water parent/instance. Only Custom23
and Custom24 change: inside the destination mask, diffuse water response is reduced
from0.60 to0.18 and the depth-dependent scatter contribution rises from0.65 to0.85.
This softens the hard direct-light colour boundary without changing the sun or cliffs.

Material02 duplicates01 and changes only Custom14. Four advected gradient-noise scales
replace the dominant regular bands within the existing destination mask. Footprint
filtering attenuates undersampled scales. No texture samples are added. The original
normal expression is returned verbatim outside the mask. The shared world plane,
WPO/physical water height, opacity, refraction, depth, foam, reflection flags and all
instance parameters remain exact. The mask fades over240–320m from the lagoon centre.
Do not claim an island-wide performance saving; whole-water shader execution is shared.

`config.json` and `config-ripples.json` own the shader code. `native-pilot.py` and
`material-study.py` run through official serial Unreal MCP, routed as
ART_ROCK_PATCH_WATER_POLISH1_ by scripts/game/new_island_rock_patch_native.py.
PREPARE/APPLY and PREPARE_RIPPLES/APPLY_RIPPLES are separate small native mutations.
Both parents compiled with empty error arrays and all four versioned assets explicitly
saved. Graph proofs verify every unaffected node/connection/property. The candidate
changes only GEN_Sea's one material binding across the complete authored world.

SAVE uses LevelEditorSubsystem.save_current_level, on the current canonical path,
after checking the before-map rollback and BuiltData hashes. It returns before any
reload. The original editor closes; OPEN_SAVED runs in a fresh editor and verifies
the complete world, shader/parameters/reflection settings and saved package hashes.
VERIFY_SURFACES also compares every accepted light/caustic/beach and canopy
custom-data/LOD/velocity field. No SaveAs or map reload while Python holds UObjects.

Saved map SHA256:349adbd489f377358d7f6e8b499e6d2ec996080ceb68f69cb67d53f54cfc6677.
BuiltData remains148e438ff455bf0e38e27abe7cba44cdf4364ba0e2d22675b210fd6b03b11589.
Rollback JourneyBeforeWaterPolish.umap.rollback:
bd49d0d86c0bfba43d16bb74433b0c79d0951189af368c38e21bd3fac45bd57f.
Fresh editor25032 verified the save from editor25040. OPEN_SAVED initially inherited
SAVE's pid/mode in its output dictionary; `fresh_pid` is the actual native readback.
saved-manifest.json clarifies save_pid versus current pid and points to the raw receipt.
The helper is corrected for future runs. Raw evidence is never rewritten.

Six candidate views, matched baseline/light-only views, a warm home pair and a fresh
reopened beach view were inspected. Initial home baseline had incomplete texture
streaming; use the warm pair for appearance comparison. The first moving high-resolution
capture produced only2 frames because capture stalls consumed the path duration; it is
not usable motion evidence. The corrected lightweight native viewport method produced44
frames over approximately14s of captured view time, with native camera records and full
settings/world restoration. Its lossless WebP preserves every pixel and actual captured
duration. Sparse monoscopic frames do not prove gameplay, temporal aliasing or VR quality.

`perf.py` alternates baseline/candidate/baseline/candidate at one fixed beach camera.
Four600-frame captures have native pose readback at start and end, identical authored
scene and no screenshots during measurement. GPU medians14.765/14.776/14.770/14.746ms;
paired candidate deltas+0.011/-0.025ms are effectively noise, not a demonstrated speedup
or statistical-equivalence/90Hz/stereo acceptance. CSV system-resolution metadata is
1920x1080; actual editor viewport pixels are not established by that metadata. The first
completed run's parser incorrectly expected View/Pos CSV fields; those fields are absent
in editor CSV. The second run uses native camera readback and retains the first evidence.

The pre-existing engine debug CustomDepthWorldUnits shader reported a D3D11 compiler
fallback during native high-resolution captures. This is not an authored water compile
failure; retain the editor logs and do not claim all engine shaders compiled cleanly.
Editor close disconnects the MCP transport before a reply; native close receipts,
LogExit/closed log and absent process prove the close. Never retry close blindly.

The audit owns actual image/motion/performance/package evidence. Current limitations:
distant reflection at the arch remains too flat, shore contact needs refinement, canopy
cards and close barrel facets still need work. NI-AAA remains active. No final user visual,
normal-control flight/taxi/berth, headset or native90Hz approval is implied.

Current playable delivery: new-island-water-polish-1. The current packaged eight-view
run and normal startup passed; complete source/cook/stage/archive recheck passed after
runtime exit. verify-cook.py includes the retained water parent and unchanged BuiltData.
Both existing PSVR2 launcher selectors changed only packaged_build, with exact prior
bytes in launcher-selection.json. The preceding reflections-1 archive remains intact.
retain-evidence.py preserves native attempts, both editors, ABAB CSVs, packaged views,
build receipts and raw logs with byte verification. See the linked audit for current
metrics and open defects. No flight/taxi/headset or final user approval is claimed.
