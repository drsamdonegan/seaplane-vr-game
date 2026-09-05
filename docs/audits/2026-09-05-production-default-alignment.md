# Production target alignment — source checkpoint

Public launch, default map/options, both cook lists, and capture/performance URL selection now
use `/Game/SeaplaneVR/Maps/L_IslandJourney_V1` with
`/Script/SeaplaneVR.SeaplaneJourneyGameMode`. This uses the authored production shore start;
the near-berth ClientBoarding fixture is not a game default. `launch.ps1 -Flat` passes both
`-flat` and `-NoHMD`, entering the real desktop Explorer path without claiming XR tracking.

`GlobalDefaultGameMode` remains the neutral `SeaplaneVRGameModeBase`. Installed UE 5.8
`GameInstance.cpp:671-676` appends `LocalMapOptions` only when no command-line map override
was supplied. Its `CreateGameModeForURL` starts with the saved WorldSettings mode (1531),
applies a valid URL `?game=` override (1534-1554), then uses the global fallback only if no
mode was selected (1591). Retaining Journey `LocalMapOptions` therefore controls default
boot without changing the bare legacy test-map fallback. The production map also has an
actual saved Journey override: root's native
`gates/foliage-placement/foliage-placement-preflight-2/receipt.json`,
`scene_before.world_defaults.default_game_mode`, is
`/Script/SeaplaneVR.SeaplaneJourneyGameMode` with WorldToMeters 100.

`RunPackagedTests.ps1` now supplies the neutral `L_FlightTest?game=...SeaplaneVRGameModeBase`
map explicitly to UAT. Otherwise this previously no-map harness would boot the new public
Journey scene before running legacy tests. Installed Gauntlet
`Gauntlet.UnrealTestConfiguration.cs:677-678` exposes `[AutoParam] Map`, and 1129-1136 forwards
it to a standalone client's GameMap. Flight.Smoke and Input.Pass0Replay spawn their own
aircraft, so FlightGameMode would be the wrong test override. Existing bare `L_FlightTest`,
`L_WaterTest`, `L_IntegratedTest`, and `L_VRDiagnostics` retain the Base fallback; no map asset
or legacy test source changes are needed. Editor-only commandlet automation does not enter
the public game boot path.

An explicit `-Map /Game/SeaplaneVR/Maps/L_Island` retains legacy access. Legacy flight uses
SeaplaneFlightGameMode; legacy sequence/static/cinematic probes retain the inert
SeaplaneVRGameModeBase. Null diagnostics require that explicit old map because their frozen
scope has not been rebuilt for Journey. All prior evidence stays in place.

The capture guard now requires the registered `r.AntiAliasingMethod=3` and rejects the obsolete
key or conflicting overrides. Identical MSAACount entries in RendererSettings/SystemSettings
remain valid. Forward shading, four requested samples, exposure, frame size,
and budgets are unchanged. The manifest labels these as requested values: actual rendered
FSceneView AA and unresolved target sample count remain unverified. UE 5.8
MovieSceneCapture.cpp initializes GameModeOverride to null; the explicit URL supplies the
Journey mode. A URL alone is not native loaded-map/GameMode proof.

Production captures use `renders/journey`; explicit legacy captures retain `renders/game`.
The existing exact-map gen:perf absence precondition remains mandatory. No production
receipt adapter or framing acceptance is invented here, so absence of that current proof
still refuses capture. Production manifests are explicitly ineligible for visual acceptance
until the current-map consumer and actual visual review are aligned. The sibling
`Seaplanes/tools/shot_stats.py` still binds the old map. The separate coverage patch makes
run_gates consume `renders/journey` and refuse ineligible/native-map-unverified manifests;
the sibling grading binding remains follow-up work.

Production performance refuses before launching a renderer or replacing evidence until an
independent-aircraft workload and native loaded-map/GameMode proof exist. Existing sequence
and AutoFly probes measure the old seated pawn. Explicit legacy timing is stored under
`perf/legacy`, labelled `acceptance_eligible=false`; old `perf/latest.json` is preserved.
Packaged and editor diagnostics now both receive their explicit map URL. No timing threshold
or required sample count is reduced.

The package source checker requires the nine configured development maps, including Journey;
Shipping retains its old diagnostic maps and adds Journey. Old package-runtime boot checks,
level/stereo consumers, input inventory, and world receipts still need the separate alignment
identified in the source audit. The coverage patch scopes its 27 automated tests separately
from three required current client campaigns, which remain UNVERIFIED. None is promoted by
this patch. The capped ClientBoarding campaign remains parked; no fourth run occurred.

Validation: `powershell -NoProfile -ExecutionPolicy Bypass -File
scripts/game/runtime_target_selftest.ps1` exercises real launcher dry runs, strict target/null
selection, neutral explicit-map fallback configuration, the real packaged test invocation's
explicit map argument, AA tamper negatives, and the actual early production-perf refusal. It never starts
Unreal. Python AST/map-list checks compare both cook variants and the strict package catalogue.
This is a source checkpoint; no cook, build, capture, performance or headset execution claim.
