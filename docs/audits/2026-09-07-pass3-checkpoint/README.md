# Pass 3 development checkpoint — 7 September 2026

The Unreal project remains a development prototype. A current package now exists,
but flight acceptance, the complete shore-to-flight-and-return journey, PSVR2/Sense,
the reference visual target and native 90 Hz remain unfinished. Blender is used for
assets; Unreal is the only runtime. The seven photographs guide style and rough
shape, with flexible island scale.

## Current package

Development archive:
`C:/Users/User/Desktop/seaplane-vr-game/gates/journey-package/build-p3-berth-checkpoint-1/archive/Windows`

Build/cook/archive attempt 1 passes with native exit 0 in 484.934 seconds. Native
compilation succeeds in 348.26 seconds. Strict verification checks the complete
source/config/content inventory, engine 5.8.2, cook response and actual cooked
bytes, archive files and required dependencies: 1,272 packages, nine maps, 27 input
packages and three teleport preview packages. The archive has 51 files totaling
1,647,743,140 bytes. These checks prove build/cook/archive only.

Package receipt SHA-256:
`24030fa1375aadc2c2a3c1bf962bdb0f48047148cc8b93c3a3258f9b2105419f`.

The package contains the restored native mooring adapter/primitives, current mass
frame, stateful powerplant, v5 keel pressure, tachometer and saved environment.
The failed flight-component mooring candidate is archived, not active. Production
still uses the fixed berth fixture. Its measured transient resting bow displacement
of +42.725 cm is not a saved geometry correction or boarding-clearance acceptance.

## Packaged tests

Each exact identity ran once through `BuildScripts/RunPackagedTests.ps1`, with a
fresh Gauntlet alias to this archive, an isolated flight-test map and an editor
controller. Native producer logs were retained before the next run. Gauntlet
removed each owned alias and stopped its clients after completion.

| Packaged identity | Result | Evidence and limitation |
|---|---|---|
| `SeaplaneVR.Flight.Smoke` | FAIL | Native Automation fails the climb and water-return assertions; peak 11.8 m/s, 1.0 m altitude; ends at the 60-second climb deadline. RunUAT exits 152. This uses the legacy source-default aircraft and scripted input, not the production DataAsset or the parked rendered feedback-pilot campaign. |
| `SeaplaneVR.Input.Pass0Replay` | PASS with warnings | Exact native identity succeeds; RunUAT exits 0. Missing legacy S21 mesh loads are reported. Does not establish tracked Sense input or production boarding. |
| `SeaplaneVR.Smoke.ChaosLifetime` | PASS with warnings | Exact native identity succeeds; RunUAT exits 0. Does not establish production transitions or a flight soak. |

Gauntlet's full log summaries are retained as reported: flight 6 errors/81 warnings,
input 3/80, lifetime 3/4 across editor and client roles. Its summary classification
does not override the exact Automation assertion result, and neither successful
identity is represented as a clean packaged run. The detailed logs identify missing
legacy S21 meshes and external connectivity warnings. No warnings were suppressed.
No packaged startup retry, PSVR2 test or additional parked flight attempt occurred.

## Plan audit

D-G5's JSBSim fallback was overdue: full realism gates remain open after Pass 2,
but later custom-model work continued without a recorded waiver or fallback.
GAME-PLAN now makes the outstanding fallback explicit and corrects the stale claim
that the Chaos adapter is still pending. A pinned-source integration assessment
must precede further custom-air-model tuning, while preserving existing hydrodynamics,
the current package and one authoritative rigid-body/force integration.

The [upstream README](https://github.com/JSBSim-Team/jsbsim/blob/master/UnrealEngine/README.md)
states UE 5.5–5.8 compatibility. Local UE 5.8.2 integration is unverified. The
[descriptor](https://github.com/JSBSim-Team/jsbsim/blob/master/UnrealEngine/Plugins/JSBSimFlightDynamicsModel/JSBSimFlightDynamicsModel.uplugin)
declares runtime/editor modules and GeoReferencing; the wrapper's
[MIT license](https://github.com/JSBSim-Team/jsbsim/blob/master/UnrealEngine/LICENSE.txt)
and library's [LGPL 2.1 file](https://github.com/JSBSim-Team/jsbsim/blob/master/COPYING)
are distinct. Primary sources checked on 7 September 2026. Nothing was installed
or switched during this package/audit checkpoint.

## Full audit

`scripts/game/run_gates.ps1 -NoUba` completed from21:23:36 to21:27:35UTC,
238.720seconds, with **45 PASS / 15 FAIL / 71 SKIP across131 gates**. Every row
was reviewed. The incremental editor build succeeds in1.28seconds; compiled proof
is `c04e716b897f5b166b6795100ccd2b1ddae26a72040aa59f9814176ffabeea80`.
The [complete report](raw/gates/p3-current-package/full-suite-1/latest.json)
and native producer reports retain failures, warnings and input hashes.

All27 editor/common tests pass cleanly (PID32152/native0). InputReplay and
ChaosLifetime client tests pass cleanly (40364/39984,native0). Flight.Smoke
(40188/native255) fails with two assertion errors and no warnings, reproducing
the packaged result: peak11.78m/s,1m altitude, pitch up to72.93degrees. All bound
inputs remain unchanged. The packaged [trajectory plot](raw/gates/p3-current-package/packaged-flight-1/trajectory.png)
was opened and reviewed: the legacy fixture remains on water with a large pitch
excursion, not a takeoff. No runtime source was changed to hide the failure.

`TEST.coverage` PASS means complete valid evidence for30 named identities;
**29 identities succeed and one fails**. Seven additional rendered campaigns
remain UNVERIFIED against current native sources. The coverage row's prose still
says six additional campaigns; its actual seven rows and37-total catalogue are
authoritative. This wording defect is recorded for the next harness maintenance.

| Remaining report failures | Meaning |
|---|---|
| Flight.Smoke / FLIGHT.smoke | Current native climb/water-return failure, independently reproduced in the package. |
| LOOK.capture / LOOK.manifest | Graded pipeline refuses missing fresh production-map proof excluding gen:perf. The separate static MCP images below are not substituted into those contracts. |
| PERF.run | No validated populated flight workload/native route proof; current device timing is unavailable. Old timing values are excluded. |
| VR.pair | Historical emulated-stereo module/map/config bindings are stale. |
| LOOP.packaged / BUILD.provenance | Legacy aggregate receipts are stale. The new build/cook archive does not establish their broader journey/reproduction contracts. |
| WORLD.build / WATER.mpc / AIRCRAFT.import | Historical producer bindings do not match current assets. |
| LEVEL.audit / SURFACE.audit / FOLIAGE.audit | Historical L_Island inventories are stale; do not treat8,086 instances as the current production placement. |
| TEST.journey_coverage | Zero of seven selected rendered campaigns have complete current bindings. Historical outcomes and caps are retained. |

G-JOURNEY and G-VISUAL remain unverified in the aggregate. The separate visual
review below is FAIL. No threshold, deadline or cap was weakened.

## Seven current visual views

Fresh Unreal MCP PID3944 inspected288 clean production actors. The initial seven
captures were taken with bShowUI=false, which only hides selected UI flags; Game
View was false and editor proxies remained visible. They are retained under
`raw/gates/p3-current-package/views` as diagnostic evidence. The capture script was
corrected to require an explicit native Game View receipt; seven matched poses
were recaptured, opened and inspected under D3D11/SM5. This is an evidence correction,
not another water/foliage/aircraft tuning attempt.

The [Game View manifest](raw/gates/p3-current-package/views-game/manifest.json)
binds the current production map and native camera arguments. All1,081 saved
Content packages remained byte-identical to the keel-pressure baseline. Game
View was restored tofalse; native CaptureViewport restores camera pose on scope
exit. Final MCP inspection remained clean, and the owned editor closed normally.

| Style row | Result | Current observation |
|---|---|---|
| Landform/composition | FAIL | Lagoon and departure opening are readable, but broad terraced slopes and the square outer sea boundary dominate. Flexible scale should serve convincing composition and flight access. |
| Rock/shore materials | FAIL | Repeating horizontal bands, largely blank pale sand, abrupt wet edge and pale slab-like dock. Wood grain exists but does not make the dock feel finished. |
| Water | FAIL | Deep lagoon blue is present, but shallow water is grey/beige with noisy highlights; an obvious ocean/backing square persists. No clear turquoise depth transition or moving stereo proof. |
| Vegetation | FAIL | Olive/deep-green tones are present, but the canopy reads as small regularly scattered crowns with broad exposed pale ground and a thin rim silhouette. |
| Lighting/atmosphere | FAIL | Readable daylight, harsh repetitive cliff shadows, broad washed-out surfaces and discontinuous sea/horizon. Bake/exposure/VR comfort remain open. |
| Aircraft/cockpit | FAIL | Red finish and six instrument faces are present; wing, nacelle, hull, struts and cockpit remain simple. Static Game View shows DATA INOP/hidden needles because no solved runtime data is flowing; earlier live needle evidence remains separate. |
| VR integration | UNVERIFIED | No current physical Sense route, moving stereo/comfort review or native90Hz acceptance. |

Views: [beach](raw/gates/p3-current-package/views-game/beach.png),
[pier](raw/gates/p3-current-package/views-game/pier.png),
[cockpit](raw/gates/p3-current-package/views-game/cockpit.png),
[taxi](raw/gates/p3-current-package/views-game/taxi-area.png),
[departure](raw/gates/p3-current-package/views-game/departure.png),
[exterior](raw/gates/p3-current-package/views-game/exterior.png),
[aerial](raw/gates/p3-current-package/views-game/aerial.png).

## Development launch and outstanding headset checklist

From the game repository:

```powershell
& scripts/game/launch.ps1 -PackagedBuild "C:/Users/User/Desktop/seaplane-vr-game/gates/journey-package/build-p3-berth-checkpoint-1/archive/Windows" -Flat
```

The dry-run resolves the current archive and production Journey map/GameMode.
Omit `-Flat` for the configured OpenXR path. This audit did not perform a new
shore startup or headset run; the build is a development inspection candidate,
not a complete-flight handoff.

Desktop mappings: focus the window, release controls and press F to resume;
WASD walks, hold T/Enter teleports, F boards/calibrates. Seated: I engine,
Up/Down throttle, WASD pitch/roll, Q/E rudder, PageUp/PageDown trim. Use Left
(left mouse) operates the gangway; M requests mooring release after full stow.
X requests exit under its interlocks. Escape opens the menu; hold R1.5seconds
for manual shore recovery. These mappings are not a promise of a completed route.

Headset checklist remains open: current stereo/tracking and actual Sense mapping;
approach, reachable boarding/calibration and control grips; departure/circuit/
landing/return/moor/exit; neutral/focus/tracking recovery; approved moving visuals;
native90Hz/compositor timing and full-route soak. Do not ask for full-flight sign-off
until the incomplete route and mooring integration are ready.

## Next work and preservation

This is an unfinished Pass3 checkpoint, not L3/release acceptance or a cap reset.
Next independent engineering work is the overdue D-G5 pinned-source integration
assessment, then the remaining mooring/player/clearance sequence and production
journey. The failed component candidate and all exhausted visual/flight/taxi/
startup/depth campaigns keep their original receipts and3/3 caps. A later recovery
sweep must be explicitly recorded with a new cause/changed implementation before
it consumes a new bounded campaign; renaming an unchanged retry is forbidden.

The package/archive and all source files remain local; raw audit evidence and exact
source snapshots are retained here. Package executables and cooked files remain at
their verified local paths and are hash-bound by the package receipt, not duplicated
into this audit. A later cook makes its original loose-cook inputs historical.
All six unrelated tracked modifications are preserved. No Blender asset edit was
needed, no saved scene change was made, and no native process remains owned here.

The retained payload manifest contains270 files/45,411,628bytes and130 active native
source bindings. `verify_index.py` checks retained bytes, actual staged Git blobs
and LFS objects, current saved aircraft, complete Content baseline and the six
unrelated modifications. Its result is archive integrity only, not product acceptance.
That check found62 pre-existing LF-index/CRLF-working-copy differences, all identical
after line-ending comparison. Root Git attributes now preserve exact native source
bytes; only those62 index entries were refreshed under `-text`. No compiled working
source bytes changed. Actual index verification passes all270 payloads/130 sources
and the current saved aircraft LFS object. No runtime behavior change or new test
pass is attributed to that source-preservation correction.
