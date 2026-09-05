# Production target alignment — source checkpoint

Public launch, default map/options, both cook lists, and capture/performance URL selection now
use `/Game/SeaplaneVR/Maps/L_IslandJourney_V1` with
`/Script/SeaplaneVR.SeaplaneJourneyGameMode`. This uses the authored production shore start;
the near-berth ClientBoarding fixture is not a game default. `launch.ps1 -Flat` passes both
`-flat` and `-NoHMD`, entering the real desktop Explorer path without claiming XR tracking.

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
`Seaplanes/tools/shot_stats.py` still binds the old map, and run_gates still reads the old
render directory; both are follow-up consumer work, not evidence that the old pixels depict
the production world.

Production performance refuses before launching a renderer or replacing evidence until an
independent-aircraft workload and native loaded-map/GameMode proof exist. Existing sequence
and AutoFly probes measure the old seated pawn. Explicit legacy timing is stored under
`perf/legacy`, labelled `acceptance_eligible=false`; old `perf/latest.json` is preserved.
Packaged and editor diagnostics now both receive their explicit map URL. No timing threshold
or required sample count is reduced.

The package source checker requires the nine configured development maps, including Journey;
Shipping retains its old diagnostic maps and adds Journey. Old package-runtime boot checks,
test inventories, level/stereo consumers, input inventory, and world receipts still need the
separate current-production alignment identified in the source audit. None is promoted by
this patch. The capped ClientBoarding campaign remains parked; no fourth run occurred.

Validation: `powershell -NoProfile -ExecutionPolicy Bypass -File
scripts/game/runtime_target_selftest.ps1` exercises real launcher dry runs, strict target/null
selection, AA tamper negatives, and the actual early production-perf refusal. It never starts
Unreal. Python AST/map-list checks compare both cook variants and the strict package catalogue.
This is a source checkpoint; no cook, build, capture, performance or headset execution claim.
