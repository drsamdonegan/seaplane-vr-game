# New island: execution steps

**Priority changed2026-09-13:** the user accepts the island and jetty as intact.
Follow [NEW-ISLAND-AAA-GOAL](NEW-ISLAND-AAA-GOAL.md) for the active art stages. This file
retains construction operations and regression context; do not restart its initial survey,
blockout or flight-test sequence before the art pass.
NI-D08 now requires the compact enclosed lagoon and natural rock arch in GAME-STATE.
Old open-mouth geometry, camera and taxi coordinates below are historical; use the current
versioned art config and measured passage for this revision.

**Packaged timing, AAA146:** set `csv.Benchmark 0` before future environment timing
captures. The development default runs 10,000 benchmark iterations at capture start,
adding about 80,000 timestamps; with `-csvNoProcessingThread`, their processing occurs
on the game thread. Keep screenshots and camera changes outside timed samples. Retain
all raw rows and report startup separately; do not silently discard spikes or infer
VR performance from a fixed monoscopic camera. The on/off/on control and limits are in
`artifacts/islands/island_02/waterline-capture-v001/REVIEW.md`. This is a measurement
setting, not a production rendering change. The original 144 ms spike's full cause
remains unproven.

Delegated by [GAME-RUNBOOK](GAME-RUNBOOK.md) for `island_02`. Requirements and acceptance are in
[NEW-ISLAND-PLAN](NEW-ISLAND-PLAN.md); the next action and evidence belong to the `NEW-ISLAND`
block in [GAME-STATE](GAME-STATE.md). Read that live queue for completed steps.

## 0. Resume and establish ownership

Read `CLAUDE.md`, the current amendments in GAME-PLAN/GAME-RUNBOOK, this feature's plan and
the top NEW-ISLAND state block. Read matching runtime contracts in
[PSVR2_UNREAL_IMPLEMENTATION_PLAN](../PSVR2_UNREAL_IMPLEMENTATION_PLAN.md) before changing
flight, water, collision or XR. Inspect `git status --short` and actual engine/process state.
Preserve unrelated dirty files. The planning session found active PIE and no level path from
the general scene query; that is not verified production-world identity or permission to
interrupt it. Inspect the loaded project and coordinate ownership before authoring.

Use Blender MCP for source authoring and Unreal MCP for scene/asset changes. Discover Unreal
with `list_toolsets` → `describe_toolset` → serial `call_tool`; never overlap Unreal calls.
Inspect actors, assets, selection and saved/unsaved state first. No retired Unity builders.
Do not restart/close an editor or stop another session's play test merely to obtain ownership.
Planning and local source inspection can continue independently.

Create a bounded audit directory under `docs/audits/new-island/` for accepted evidence.
Use D: for large temporary source/render/build output as the existing pipeline does; inspect
current storage before allocating it. Keep reusable scripts/config in `scripts/game/` and
versioned source/provenance in the repository, with existing Git LFS rules for binaries.

## 1. Survey home, aircraft and ocean — NI-01

Capture a current baseline: source revision and dirty-file hashes, map/assets, home actor
transforms, water configuration, current package and six useful player/flight views. Inspect
the latest berth/ripple audit before repeating anything it already proves.

Measure full aircraft span/length/draft, floats, propeller/wing clearance, taxi turning radius,
safe current takeoff and landing behaviour, home departure heading and obstacles. Record
actual cruise ground speed and touchdown-to-taxi rollout on open water. Inspect water render
extent, provider bounds, lagoon centre/attenuation, seabed and recovery/world limits.

If the existing plane cannot complete the baseline flight, make that a named dependency.
Diagnose through normal controls and focused runtime tests, respecting the latest flight
decisions and prior failed evidence; do not start another unbounded air-model tuning loop.
Independent destination source blockout can proceed, but NI-FLIGHT cannot pass.

Verify: a measured route/aircraft survey, the real loaded map identity and a protected home
baseline. Exact destination heading/transform is selected from this evidence, not from photos.

## 2. Set the route and build a separate blockout — NI-02

Create `scripts/game/new_island.json` as the eventual single config for `island_02`: schema
version, deterministic seed, source/local coordinate convention, world transform, dimensions,
entrance/landing/taxi corridors, water/bathymetry regions, jetty parameters and review cameras.
Read the existing file and live state before editing it; preserve the source revision manifest.
Keep proposal values visibly provisional until measured. No builder literals for tunables.

Author separate Blender source with outer mass, tall inner wall, beach, seabed and open entrance.
Import under a new destination namespace using a bounded, rerunnable builder that manages only
its own tagged assets/actors. Never run a whole-world rebuild against the accepted home map
unless its exact reconstruction has been proved. Inspect silhouette from air and entrance from
water; retain simple untextured geometry until the route works.

Verify: distinct second island in the current world; scale and world transform read back;
baseline home content preserved. Blockout collision matches visible geometry.

## 3. Make the water landing and taxi route work — NI-03

Extend the existing ocean/service only where the survey proves it necessary. Add destination
depth/shelter data without replacing home water behaviour. Inspect singular lagoon-centre
assumptions, including `WaterSurfaceSubsystem.cpp`, `GeneratedWaterProvider.cpp` and
`WaveRenderSnapshot.h`; choose the smallest justified regional extension. Sample both ends
and the transit. Ensure rendering and physics use a coherent water level/time source.

Sweep the complete aircraft envelope through the approach, landing, rollout, entrance and
turning area. Check actual draft plus wave/under-keel margin along the taxi route. Fly a real
blockout journey from home with ordinary input and retained telemetry. Default to external
water landing followed by taxi. Widen/reposition the destination before changing the plane.
Prove a go-around and outward taxi/departure path. Record any root cause that blocks landing.

Verify: NI-WORLD and the first successful NI-FLIGHT trial, including actual cockpit/arrival
views. Do not substitute a spawned destination aircraft or a debug teleport for this check.

## 4. Build and prove the barrel jetty — NI-04

Author barrel pairs, supporting beams, wood slabs/planks, ties, fenders and shore gangway in
Blender at physical scale. Reuse suitable materials through destination-specific instances.
Integrate a bounded water-following assembly, keeping collision and anchors synchronized.
Make low-cost collision continuous under the boards and keep fittings out of aircraft paths.

Review from cockpit/water level and from the beach. Test approach on both usable sides and
a missed approach/turn-away. Measure float-to-fender distance and all-part clearance. Record
ten seconds within the plan's near-berth envelope using manual controls. A fixed blockout pier
can help earlier tests but does not satisfy the final floating-barrel construction gate.

Verify: NI-JETTY. Destination mooring/disembarkation remains an optional follow-on unless the
user requests it; it must not hold up the requested land-and-taxi deliverable.

## 5. Calibrate the one-minute journey — NI-05

Run three successful direct home-to-destination trips in the same baseline conditions.
Telemetry must mark liftoff, touchdown, taxi and arrival, actual horizontal ground track,
speeds and timestamps. Use sustained contact/airborne state to reject momentary wave skips.
Configure and document that event detection before measuring, and retain raw samples.

Aim for 60 seconds airborne and require 45–75 in all three runs. Move the destination as a
single assembly, including collision, seabed, jetty, regional water data, anchors and captures,
if time is outside the range. Rerun affected route checks after moving it. Record median and
range alongside total berth-to-berth time. Fly one destination-to-home return as regression.

Verify: NI-FLIGHT, NI-TIME and NI-RETURN. Do this before expensive cliff/foliage detailing.

## 6. Develop the reference appearance — NI-06

In separate review cycles, refine large limestone forms and material scale, broken waterline
contacts, pale beach, continuous bathymetry/depth colour, then varied wooded rim. Finish the
jetty's close wood/metal/rope details and modest camp. Preserve the proved flight/taxi lanes.
Use the reference archive in its new ordering; Photos 6 and 7 were swapped in the older archive.

Every visual cycle includes fresh actual Unreal views: distant island silhouette, overhead
lagoon, cockpit final, entrance taxi, jetty at float height, beach looking back to aircraft.
Add a moving approach/taxi capture to expose popping, shimmer and water discontinuities.
Inspect images rather than accepting a successful import or a material readback as quality.
Keep an accepted source/native pair and record rejects with the defect and attempted approach.

Verify: NI-VISUAL review evidence, no route regression, no unexplained home visual change.
User approval remains a separate recorded result; never infer it from absence of a reply.

## 7. Optimize, save, reopen and package — NI-07

Profile the combined world from departure, midway with both islands visible, approach,
water landing and close jetty views. Measure CPU/GPU/frame pacing and memory/streaming at
recorded settings, compared with the home baseline. Optimize destination LODs/instancing,
material cost and distant visibility without hiding the island during approach. Retain the
master device target and the existing distinction between desktop and headset evidence.

Explicitly save changed assets/maps and compile changed Blueprints. If C++ changes, build
`SeaplaneVREditor` for the configured UE 5.8 project and run relevant focused automation tests
before broader checks. After a new MCP UFUNCTION, restart with ownership established; after
toolset hot reload, refresh tools/reconnect as required by AGENTS.md.

Reopen the saved scene, verify the source/native manifest, then build and inspect a current
package. Reuse the real harness below after reading its current parameters; these names are
entrypoints, not claims that existing tests already cover two islands:

- `scripts/game/run_editor_tests.ps1` and `run_flight_test.ps1` for focused native/runtime checks.
- `scripts/game/run_journey_binding_checks.ps1` and `run_journey_integration_checks.ps1` for journey contracts.
- `scripts/game/build_journey_package.ps1`, `package_check.py` and `package_runtime_check.py` for delivery.
- `scripts/game/capture_packaged_startup.ps1`, `run_journey_package_boot.ps1` and `run_journey_client.ps1` for launch/observation.
- `scripts/game/perf_probe.ps1` and appropriate master gates for performance and final regression.

Inspect and extend meaningful route tests where necessary: current one-island assertions can
hard-code berth/layout or provider assumptions. Do not run destructive rebuilds or assume a
green one-island test proves the new route. Verify the second island and dependencies cooked,
the correct package launches, and an actual packaged flight reaches the jetty. Keep the prior
playable archive as rollback; switch launchers only after the candidate passes delivery checks.

Verify: NI-PRESERVE, NI-PERF and NI-DELIVERY, with failures and device gaps explicitly stated.

## 8. Review and iterate — NI-08

Deliver the exact playable build path, concise controls/route guidance, representative actual
screenshots, flight timing and gate status. Ask for feedback on the concrete island and trip.
Record requested changes as ordered work with stable IDs, required checks and an exact next
action. Reopen only affected gates; retain prior valid evidence when inputs have not changed.
Continue independent repairs while any optional user feedback is pending.

After every stage or attempted revision, update the NEW-ISLAND state block with accepted
source/native/package, receipts, attempt count, result and next action. Commit only scoped
changes after inspection; never include unrelated work. If a commit is not made, record exact
dirty paths/hashes so a future session can recover them. Completion requires the plan's gates;
do not mark the implementation done merely because one work session ends.
