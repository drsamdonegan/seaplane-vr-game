# Construction state at the change of goal

Historical snapshot captured2026-09-13. Some next-action statements below were stale
at the instant of handoff. The corrections and accepted state are in the new top
GAME-STATE block and NEW-ISLAND-AAA-GOAL. This is evidence, not an active work order.

<!-- NEW-ISLAND-STATE: update this block in place; do not prepend duplicate checkpoints -->
# NEW-ISLAND — current feature queue

Updated 2026-09-13. **First direct flight59.67 s; barrel jetty saved and moving in PIE; second flight active.**
Request: new second island, approximately one minute of flight from home, reference limestone
lagoon and floating barrel/wood jetty. See [plan](NEW-ISLAND-PLAN.md),
[runbook](NEW-ISLAND-RUNBOOK.md), [resume prompt](NEW-ISLAND-PROMPT.md),
[references](../reference/new-island-2026-09-13/README.md) and
[planning audit](../audits/new-island/2026-09-13-plan/README.md).

This block is the live queue for `island_02`; historical home-island checkpoints below remain
evidence. New-island work follows this queue rather than resuming old home-cliff corrections.

**ACTIVE / ownership:** root / task 01a099e6-8286-7080-9e11-e1a188f77df7. Previous owner
verified idle/interrupted, leftover PIE stopped. Editor19644 surveyed 522 actors/1698 packages
and closed cleanly. Blender3376 authored/saved/reopened the separate v001 blockout and closed.
Editor6508 imported/placed/saved it and closed cleanly. Fresh editor11052 completed the actual
flight/arrival review, restored background throttle, stopped owned PIE, passed post-flight
preservation audit and closed cleanly. Blender8868 authored, saved, reopened and inspected the
two-mesh barrel jetty source, then closed cleanly. New C++ anchored jetty/shore-link actor and
pose automation test built successfully (jetty-editor-build-1.log). Focused FloatingJettyPose
test PASS, zero warnings/errors (jetty-tests-1/index.json). Fresh editor19096 owns the GPU and
PIE; background throttle temporarily disabled via INPUT_TICK_BEGIN. Restore with TICK_END
before stopping PIE. Active ordinary-input FLIGHT_OUTBOUND run `island02-outbound-2`; inspect
its result before any further input. Never overlap a flight pilot with other input actions.

**Exact next action:** monitor OUTBOUND2, then replay TAXI_IN with the STOP age fix. Use its
actual coast-down measurements to approach a berth beside the new jetty; measure real
float/fender and all-part clearance, turn-away and return. The saved source is
`artifacts/islands/island_02/jetty-v001/DriftwoodCove_BarrelJetty.blend`, SHA256
`6ba19a852c64348391db020c2e2a40b776783d51ca4457941c12461d9267d45b`.
Three source previews inspected; 24 lashed drums, floating deck and separate hinged shore link.
Runtime motion PASS: 64 samples over13.153s, height range4.9963cm, maximum trace contact
error0.000183cm; shore endpoints remain joined. Geometry/collision support PASS, not close
taxi or final art acceptance. Preserve the proved blockout and home. Repeat direct flights
after jetty integration; the finite taxi STOP transition fix still needs its own replay.
Destination placement2 is saved at [234000,312000,0] cm (3.9 km from origin), same yaw.
Do not overlap input operations. NewIslandTools FLIGHT_*
dispatches `new_island_flight_review.py`; PLAY_* native journey, INPUT_* finite Enhanced Input.
No pose/physics, focus or ownership bypass. First measure departure/rollout, then NI-03/04.

| ID | Work | Status | Attempts / evidence |
|---|---|---|---|
| NI-00 | Durable brief, runbook, prompt and ordered reference archive | COMPLETE | Seven copied attachments hash-match; planning audit linked above |
| NI-01 | Survey current home, aircraft, flight and ocean; establish ownership | PARTIAL | Geometry/ocean/speed/takeoff/landing/rollout measured; turning/go-around/return remain |
| NI-02 | Separate config/source/blockout and destination placement | COMPLETE | Source1, 17 imports, save and fresh audit PASS; 6 source/native views inspected |
| NI-03 | Continuous water, collision, landing lane and taxi entrance | ACTIVE | Static checks PASS; OUTBOUND1 normal-input landing PASS, taxi-in STOP fix needs replay |
| NI-04 | Barrel-and-wood floating jetty and safe close taxi | ACTIVE | Source/native exact, build/focused test/live motion/static contact PASS; close taxi/both sides/turn-away pending |
| NI-05 | Three timed flights plus return regression | ACTIVE | OUTBOUND1 59.66764 s; still need jetty, two repeats, go-around/return |
| NI-06 | Reference art and moving view review | TODO | 0 |
| NI-07 | Performance, saves/reopen, current package and played verification | TODO | 0 |
| NI-08 | User review and ordered refinements | TODO | New-island feedback/approval not yet requested |

**Implementation checkpoint:** `29d79b6a` contains the source/native blockout, scene addition,
validation tools and [audit](../audits/new-island/2026-09-13-blockout/README.md).
`6a082f37` contains the first-flight pilot, placement2 and flight evidence. Uncommitted
follow-on: barrel jetty source/authoring, runtime actor/test and this live state.
Actual home walk-pier/approach/board/seat PASS. Ramp stow PASS on attempt3 after an ordinary
Slate viewport click/release armed the existing raw-key guard. First2 injections were ignored
by that guard; it was not bypassed. Mooring release PASS. Taxi1 overshot a close waypoint and
hit the test's x=-20 m boundary; engine shut down and aircraft settled upright at approximately
[-33.84,-119.74,1.265] m, heading66.93 degrees. This is a review-pilot route failure, not an
accepted taxi completion or flight-model failure. Departure1 uses a gradual look-ahead turn
from this actual stopped position. Raw receipts under environment-gates/native/island02-*.
Departure1 actually took off, cruised near50 m/s and landed on open water. Measured airborne
37.178 s and about400 m rollout; the finite test failed its overly strict engine-mode stop
criterion while RPM was0.009 and speed0.359 m/s. Later settled readback: engine0/RPM0/speed0,
upright, no nonfinite; no destination arrival claimed. Pilot refinement retains pitch trim
across phases, slows before descent and uses the runtime's5RPM hazard threshold for STOP.
Initial approach had approximately-2.9 m/s descent just before first water contact; retain
as a steep approach trial, not the desired arrival. PIE1 stopped, background throttle restored.
Placement2 moved only17 owned actors, exact geometry/home preservation and route checks PASS;
actual moved aerial inspected, SAVE map SHA256
`82093c1d44e022725fbfe39b0ee39d05e9bf743e6d790cbb19246f5980fcea9c`.
Placement2 fresh audit19096 PASS before jetty addition. Exact original authoring config
is now archived beside source; geometry/material/seed validation remains strict while position
and trial metadata can change independently. Trial2 PIE starts from normal home spawn.
OUTBOUND1 now PASS: ordinary home walk/board/seat/ramp/unmoor, gradual taxi alignment, takeoff,
turn toward destination, deceleration, water landing and upright stop. 59.66764 s airborne,
approximately2788 m airborne ground track, takeoff425 m, touchdown35.96 m/s, rollout293 m;
no nonfinite, final speed<0.5 and propeller<5RPM. Last dry descent sample -2.63 m/s: approach
can still soften; do not imply a perfect gentle landing or manual/headset evidence. Actual
flight/landed cockpit PNGs inspected. Raw result, exact executing pilot snapshot and metrics
are in flight/island02-outbound-1. TAXI_IN1 follows the same aircraft, no respawn/teleport.
TAXI_IN1 reached localY115 m through the entrance, near centreline, upright at3.29 m/s. Its
STOP transition reused the preceding phase's age and falsely hit its90 s deadline immediately,
ending the pilot before engine shutdown. Retained failure. Ordinary INPUT_ENGINE then stopped
the engine; later arrival readback near localY221 m: speed0.02046 m/s, RPM0.0000297, upright,
all14 water probes wet, no nonfinite. The actual in-lagoon cockpit view was inspected. This
proves physical passage, not a clean completed taxi test or jetty clearance. Fixed STOP to
calculate its new phase age and added an ordinary engine-stop input on finite review failure;
replay remains pending. Post-flight AUDIT preserves all home state and saved placement2 hash.

**Jetty checkpoint:** 24 lashed barrels, 26m x2.4m deck at45cm freeboard, 11m hinged shore link.
Imported2 meshes/54444triangles exactly (0cm source/native vertex error),14 new native assets
under `/Game/SeaplaneVR/Islands/Island02/Jetty_V1`. One `SeaplaneFloatingJetty_0` actor tagged
`island_02:jetty_v1`, anchor [246780,329040,0]cm. Wood uses a destination-specific instance;
no home material edits. Fixed hinge10.9498cm above terrain with supporting beam contact;
nearest barrel bottom70.8033cm above seabed.16 static deck/link traces match0.000081cm.
Three actual native views inspected; regular pale wood and faceted drums need art refinement.
Explicit SAVE map SHA256 `692a277c310ba06ed732df2c846cc74e3c15842b694c772402b5abb0b83f7308`,
18 destination actors, all529 home actor records/1697 protected non-map packages unchanged.
This new jetty map still needs fresh reopen. Native receipts in new-island/jetty-native;
runtime read-only watch `island02-jetty-motion-1` PASS. First material import stopped on UE5.8
setter false-return quirk; read-back verification recovered only its unsaved wood instance.
No other importer failures. No Blueprint edits. New UFUNCTION loaded by fresh19096 after build.

**Accepted baseline:** repository HEAD at planning start `87206c5b` (package-selection
checkpoint); last recorded playable source `2892d09f`, archive
`D:/SeaplaneVR-Builds/lagoon-ripples1-1/archive/Windows`. Production map configured as
`/Game/SeaplaneVR/Maps/L_IslandJourney_V1`; recorded saved map SHA256
`be8e8b16519da5442f0d08674408e2308ef4de6a196e8f5b326496cfdce2daf8`,
1698 native packages, baseline `lagoonripple1-fresh-close-1`. These are existing records,
not a fresh package/scene acceptance performed by the planning task. Preserve accepted
cliffs, cosy lagoon, beach, corrected berth, ripples and input/flight behaviour.

**Destination source:** `artifacts/islands/island_02/v001/DriftwoodCove_Blockout.blend`,
manifest/17 FBX/17 mesh arrays and three source previews. Deterministic closed solids,
fresh Blender source vertices exact. Config `scripts/game/new_island.json` sets provisional
world [234000,312000,0] cm, yaw -36.86989764584402 degrees, 3.9 km from world origin, open
entrance toward home. Native assets `/Game/SeaplaneVR/Islands/Island02/Blockout_V1`, 17 tagged
actors, 9280 triangles. Placement1 saved/fresh map SHA256
`eeeba63de8827ef37e4c129e340b79d0a1af1bb89b390bbb8014549e44e9d34a`; current placement2 hash above.
Fresh audit11052 preserves 529 home actor records and all 1697 non-map home packages exactly.
Current new-island package = NONE; public launchers retain accepted home archive. Broad simple massing is a route
blockout only; reference cliff detail, vegetation, water colour and jetty remain unbuilt.
Survey/source evidence: `D:/SeaplaneVR-Authoring/new-island/` (native/island02-survey-1,
author-v1.json, preview-v1.json, native/island02-save-1 and island02-fresh-audit-1).
Native geometry max coordinate error 0 cm; native contact max error 0.00112 cm; sampled lane
depth minimum 14.1279 m (8 open-sea samples have no hit down to 60 m). Four full box sweeps clear.
Pilot1 imported correctly but verification failed on unavailable embedded numpy; pilot2 used
host-derived expectations and passed; all17 imported and checked. No failed receipt deleted.
Rollback copy D:/SeaplaneVR-Authoring/new-island/rollback/L_IslandJourney_V1-before-island02.umap
matches the original map hash above. Measured aircraft 8.24 x 10.5 x 3.68 m including all static
parts; float source bottoms -1.7 m under body datum. GEN_Sea spans +/-10 km and sits at Z=0.
Runtime source currently accepts flat water; wave activation is explicitly deferred, so
adding new physical wave regions is not required merely for initial destination placement.
Timing = target 60 s airborne, acceptable 45–75 s on three ordinary direct flights.
Measured speed/time/rollout/jetty clearance = NOT MEASURED.
Gate status: NI-REF PASS; NI-PRESERVE source/native PASS (package pending); NI-WORLD static
checks PASS (played route pending); NI-FLIGHT/TIME/JETTY/RETURN/VISUAL/PERF/DELIVERY open.

**Open dependencies:** existing full current departure/return not proved by the latest home
checkpoint; single-provider/lagoon-centre assumptions require inspection; no destination
flight dimensions or performance budget measured. Physical PSVR2 testing remains user-reported
complete and is not an independent-work blocker; no new island headset measurements claimed.

**Dirty work:** three pre-existing modified scripts (`continuous_cliff_native.json`,
`lagoon_flight_review.py`, `verify_eastern_cliff_native.py` under scripts/game), two Unreal
file-order logs and numerous untracked art outputs were present. Do not stage, overwrite or
revert those unrelated files. Current task owns new_island scripts/config/source/native folder,
NewIslandTools/init registration, Start-UnrealMcp -Flat option, map addition and linked docs.

**Decision log:**

- NI-D01 (2026-09-13): this is a separate destination; preserve home instead of replacing it.
- NI-D02: one minute means liftoff to sustained touchdown; record taxi/boarding separately.
- NI-D03: retain the enclosed visual feel with an open water entrance and external landing lane.
- NI-D04: written floating-barrel/wood construction overrides reference timber piles; close
  taxi is required, destination mooring/disembarkation is optional follow-on.
- NI-D05: prove route and timing before detailed art; spacing/dimensions are tunable proposals.
- NI-D06: archive exact new photo order; Photos 6/7 differ in order from the older archive.

**On every update:** record current owner/process/world, stage/result/attempt count, accepted
source/config/map/package hashes, evidence, rejected approaches, changed decisions and the
next executable action here. Retain failure history in linked audits. Revalidate volatile
state after compaction; do not reset the queue or call the implementation complete at plan stage.
<!-- /NEW-ISLAND-STATE -->
