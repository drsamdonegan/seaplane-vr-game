# Execution-plan audit — 5 September 2026

For the current user-directed environment priority, read the
[7 September environment status](2026-09-07-environment-status.md) and the live GAME-STATE.
The dated Pass1 checkpoint below is historical and does not describe the current saved scene.

Latest complete audit: [6 September Pass1 exit](2026-09-06-pass1-exit/README.md),42 PASS/15 FAIL/67 SKIP. Current package/shore startup passes; Flight.Smoke fails. Seven fresh Unreal views fail the reference-quality target. Pass1 exits as unfinished work, with all gameplay/visual/device gaps carried forward. The older dated checkpoints below retain their original scope.

**Current status: Pass1 remains incomplete.** Unreal is the only playable runtime;
Blender supplies assets. Build16 and all six focused Journey editor tests pass. A fresh
Development package now passes source/cook/archive verification and all19 native shore
startup checks: correct production world, possessed explorer/independent aircraft,
supported floor, mooring, exact57 input mappings, neutral advancing physics and a real
1280x720 viewport callback. [Current package and startup evidence](2026-09-06-journey-package/README.md)
records the failures and corrections. The desktop prompt is readable; the image also
shows34 unbuilt-lighting objects. Complete boarding/flight/return, actual PSVR2, route
frame budget and user visual approval remain unverified.

All21 foliage derivatives pass native/source correspondence and a fresh-editor audit.
[The complete mesh checkpoint](2026-09-05-foliage-native-rollout/verified-meshes-21/manifest.json)
retains their assets and evidence. Placement is PARKED3/3: an editor Billboard classification failure, a reconstructed
HISM retaining zero instances, then a Python setter unavailable despite C++ reflection.
The third run stopped before instance addition or save. [Raw cycle3 traces and byte verification](2026-09-05-foliage-native-rollout/placement-failure-3/manifest.json)
confirm the unsaved candidate was discarded, map39b and all1033 protected Content
packages unchanged. A next-pass correction is being prepared; no current forest,
culling or appearance milestone passed.

Explicit red paint and clearer glass now persist across ten aircraft material overrides,
[verified in a fresh editor](2026-09-05-aircraft-surfaces/verified-surfaces-1/manifest.json).
The clean earlier image was already coral-red; old grey screenshots did not prove lost
source colour. The corrected registered MSAA selection makes cockpit labels and dial
numerals substantially clearer in [matched native captures](2026-09-05-msaa-selection/native-cycle-1/manifest.json).
Actual view/sample allocation, motion, stereo and frame-budget acceptance remain open.

The rendered ClientBoarding campaign is parked at3/3. Its diagnosed initial movement
correction is compiled but has not been measured in another client run. Water, cliffs,
dock and vegetation still fall below the reference target. The single grazing-opacity
water experiment ran, made the shallow floor brighter without useful colour/depth gain,
and was rolled back with full world semantics verified. [The comparison and rollback](2026-09-05-water-grazing-control/native-cycle-1/manifest.json)
are retained. Current map5a73 has the original water slot; serialization changed its hash
from39b, so a renewed fresh scene checkpoint is required for future placement. Production
launch/cook/test defaults and evidence consumers are now aligned in source, with110
focused host controls passing. The separate native package/shore checkpoint above now supplies scoped startup proof. The [live queue](../../../Seaplanes/docs/goals/GAME-STATE.md) owns next work.

Dated entries below are historical snapshots; the current status above takes precedence.

**21:23 current checkpoint:** Production island placement and the five detailed
cockpit replacements persist in a fresh editor. The cockpit recovery verified all
28 aircraft parts and the full scene; its earlier crashed save/reload remains a
separate failed operation. The first foliage prototype now passes actual native
import and fresh-editor source correspondence across four LODs, with its saved
asset and 56 evidence payloads retained in [the pilot archive](2026-09-05-foliage-native-pilot/verified-prototype-1/manifest.json).
The other 20 prototypes and forest placement are next.

Build10 passes. Rendered boarding cycle3 now reaches Approaching after a valid
initial F release, but a combined context/ground/held-key assertion fails before
boarding. The three-cycle campaign is parked pending source diagnosis. Current
seat imagery shows the new panel and an obstructive white-looking windscreen;
explicit red paint and glass materials are being prepared. Visual quality remains
well below the references. OpenXR1.0 fallback succeeds, followed by SteamVR instance
path-conformance failure; [the current XR diagnosis](2026-09-05-openxr-instance-diagnosis.md)
replaces the old version-negotiation explanation. A current package, complete
journey, frame budget, actual PSVR2 controls and user visual acceptance remain open.

**20:38 current checkpoint:** The retained fixture and full production island now
have corrected aircraft/Start rotations, independently verified native axes and
successful fresh-editor persistence. Fixture Start also has a measured2cm margin.
Rendered boarding cycle2 now spawns the possessed explorer; it fails at the mapped
F resume transition before boarding. Its exit255 and unchanged inputs are captured
cleanly. The earlier spawn blocker is fixed, while full gameplay remains unverified.
The actual production dock viewport shows coarse gray aircraft, placeholder timber,
pale water and unfinished vegetation: it plainly does not meet the reference target.
Production evidence: [rotation repair](2026-09-05-navigation-scene/rotation-repair/manifest.json).
Improved cockpit meshes are imported but not yet assigned. Package, full shore-to-flight
loop, frame budget, PSVR2 controls and user visual acceptance remain open.

**20:01 correction:** Native scene properties prove the saved fixture and production
candidate put the aircraft/player start at pitch90 rather than intended yaw90.
A positional Rotator constructor permuted angles; its own round-trip check missed
that error. Earlier saved fixture PASS cannot establish orientation or readiness.
Persistence of collision settings and current-owned Hull resolution remain separate
observed facts. The named-angle/independent-axis correction and retained-map repairs
are in progress. First rendered boarding still fails supported spawn; no gameplay,
AAA, package or headset milestone has passed.

**19:40 current execution update:** Unreal is the only runtime. Build9 and both
native MooringBinding/GangwayMath tests pass. The retained boarding fixture now
passes strict save/reload and a fresh-process AUDIT: current-owned Hull resolution,
persistent noncolliding dock render, unchanged data and stable authored identity.
The first rendered ClientBoarding attempt ran but failed at player spawn: the
production GameMode reports no clear supported capsule at PlayerStart. It does
not establish boarding or input success. Raw native failure is retained; a separate
launcher output-file sharing failure also prevented its final verification receipt.
Production island assembly, actual moving gangway, current package, visual quality
and PSVR2 acceptance remain open. The Pass1 queue owns live status.

**18:48 historical execution update:** Unreal is the only runtime. All107 new island
meshes and aircraft/cockpit prerequisites pass native import and fresh-editor checks.
The integrated physics completed an isolated takeoff/circuit/engine-off landing;
persistent explorer/input/boarding code builds. The complete boarding fixture now
saves, but a Blueprint component reference becomes null when reloaded. Three scene
creation cycles are parked with raw evidence; a durable native binding fix is next.
Physical gangway source is integrated but unbuilt. Full island placement, rendered
boarding, current package, PSVR2 and reference-quality visual acceptance remain open.
The [Pass1 queue](../../../Seaplanes/docs/goals/GAME-STATE.md) owns live status;
dated findings below describe their original checkpoints.

**We are at the beginning of Pass 1, with a substantial environment prototype and runtime
scaffolding, but no verified playable shore-to-flight experience.** Pass 0 was tagged as a
breadth-first snapshot: six tracks reached their recorded L0 checks and five were parked.
That tag is not a completed game milestone. Neither reference-quality visuals nor PSVR2
end-to-end acceptance has been demonstrated.

The initial checkpoint was a documentation, code, saved-evidence and visual audit. It ran
no new Unreal build, flight test, package, performance capture or headset test. The immutable audit
initial summary is [evidence.json](2026-09-05/evidence.json); its collector records hashes and
checks saved bindings. A [follow-up snapshot](2026-09-05/evidence-after-recovery.json)
captures implementation progress made during the audit. Runtime ownership/changes were preserved.

**10:10 runtime follow-up:** after verified handoff from the idle implementation task,
a clean build succeeded and all ten required tests executed in their correct contexts.
Coverage is PASS; nine tests pass and Flight.Smoke fails (about 21.0 m/s and 1.1 m altitude).
The [test checkpoint](2026-09-05-test-coverage.md) preserves all reports and bindings.
New binary hashes invalidate earlier capture/level-audit freshness; those remain historical
until refreshed. No packaged journey or headset acceptance has occurred.

**11:07 diagnostic checkpoint:** the runtime null-mode implementation builds, and its three
new configuration/hash/scope automation tests pass in-engine with no errors or warnings.
The required inventory is now 13 tests (10 editor, 3 client); the complete expanded suite
has not yet passed through its orchestrator. Diagnostic materials were authored, compiled
and saved through Unreal MCP, then inspected after an editor restart. Rock is unlit; flat
water has a `(0,0,1)` normal and disconnected displacement. Production material/map hashes
remain unchanged. These are diagnostic controls, not visual improvements.

The first disabled-mode capture was correctly rejected when a bound host script changed
during the run. Its retained image is diagnostic only: floating trees, stretched/repetitive
cliffs, pale water, unfinished shore props and a detached dark mesh remain conspicuous.
It does not meet the reference quality target. Review also found a missing host-side check
of each mode's actual before/after effect; that correction precedes new diagnostic runs.

**Update during the audit:** the implementation task committed level-audit recovery as
`2acfb6c`. Its fresh material/foliage audit now has current source bindings and passes all
19 integrity checks, 7 surface checks and 11 foliage checks. The latest focused aggregate
at that checkpoint had 89 rows: 56 PASS / 29 FAIL / 3 SKIP / 1 INFO. Subsequent commit
`059d7ff` closed source-bound capture freshness; the recorded focused aggregate became
90 rows: 57 PASS / 28 FAIL / 4 SKIP / 1 INFO. It uses a one-test report and skips
build/capture/perf, so it does not replace the full no-skip snapshot or establish gameplay.

**09:38 asset follow-up:** [MCP-built aircraft candidate](2026-09-05-aircraft-l1-candidate.md)
adds a curved hull, open cockpit and shaped wing in an isolated worktree. Its 32/32 export
checks and two inspected studio views are source evidence only. The
[boarding/runtime audit](2026-09-05-boarding-runtime-gap.md) confirms there is no shore
character/transition owner or physical Sense control route yet. Main runtime ownership and
Unreal assets remain unchanged; the game's playability and visual target remain unpassed.

## Product direction confirmed by the user

1. High-quality island/lagoon graphics and environmental presence are a core deliverable.
2. PSVR2 and Sense controls must support shore movement, approaching the seaplane, boarding,
   realistic cockpit operation, and flying out of the lagoon.
3. The [seven images](../reference/style-2026-09-05/README.md) are style and rough-shape
   references. Exact geography, image composition and scale are not acceptance requirements.
4. Keep the existing return/landing/mooring/exit loop. A seated diagnostic launch remains useful,
   but cannot replace the required shore-to-cockpit journey.

The previously accepted production path uses the **Blender bundle as world source and Unreal
as the PSVR2 runtime**. Unity currently retains a procedural world project, art references and
grading tools; it is not a second implemented PSVR2 game. The user subsequently corrected
“Unity” to “Blender” and confirmed Unreal-only playability. Blender may author assets, using
Blender MCP and Unreal MCP for changes. U-7 is resolved; no second runtime is required.

## Evidence by track

| Track | Recorded level | What exists / what prevents completion |
|---|---|---|
| A Harness | L0; P1.A1 incomplete | Build/capture/perf tools and reports exist. Level-audit recovery and source-bound capture freshness are committed/verified; null modes and exact client test coverage remain open. |
| B World | L0 parked | Valid bundle `island-6a94452fb58f8072`; current island renders. Idempotent world assembly stopped on 49 ambiguous prop names; full fresh Windows regeneration remains unproved. |
| C Lighting | L0 | One sun/skylight/manual exposure. Baked indirect light and finished lighting are not established. |
| D Surfaces | L0 structural checks | Materials resolve. This proves wiring, not visual quality; repetitive cliffs and weak shore materials remain visible. |
| E Water | L0 | Flat provider and neutral material-collection parity proven. Waves, richer depth/read, wakes and planing integration remain. |
| F Vegetation | L0 structural checks | 49 HISM components, 8,086 instances, 27 meshes; collision disabled. One LOD and unlimited culls are recorded; saved views show poor canopy forms and floating vegetation. |
| G Aircraft | L0 parked | Scripted 28-part aircraft import exists, but its wing is 10.5 uu instead of 1,050 uu. Hull material and smoothing also fail. The visible legacy red plane and proxy cockpit are not the completed gameplay asset. |
| H Flight | L0 parked | Force model and four-probe buoyancy exist. Best recorded water run reached 20.96 m/s and 1.05 m altitude; no successful takeoff/circuit. Airborne diagnostic was unstable. |
| I VR player | L0 scaffold | Seven-action gamepad contract, replay and emulated stereo work. Shore locomotion, boarding and physical Sense cockpit interaction are not implemented/proven. No accepted live-headset loop. |
| J Loop/package | L0 parked | Retained Development archive boots the cove/cockpit in about 23 s. It predates the final map/source boundary and is not a current acceptance build. |
| K Performance | L0 parked | Two repeatable fixed-camera stereo traces exist. No accepted packaged-flight route; scripted aircraft hit `COLV_IslandMass` after 4.777 s. |

The current source has nine gameplay-module C++ implementation files / 934 lines, plus the
diagnostics and test modules. The old “53 lines/no pawn/no flight” summary is obsolete.
The audit found ten named test declarations, including a new uncommitted audit-bridge test;
test declarations are not proof that all contexts have run.

## Findings requiring action

### 1. The plan weakened a required user journey

GAME-PLAN D-G10 and I-L3 deferred boarding and allowed “start seated” as the final fallback.
The older runtime spec already describes a persistent VR character, traversal, boarding,
calibration and cockpit controls. The user's current request makes those required.

**Change:** migrate from the aircraft-owned test rig to the spec's persistent
`AVRExplorerCharacter` during P1.I. Complete shore traversal, board/calibrate, physical
controls and safe exit/recovery in the same functional slice. P1.J must start at the beach.
Polish boarding later; do not defer its existence to Pass 3.

### 2. Passing infrastructure was being confused with passing the product

The last full no-skip `gates/latest.json` snapshot, preserved in the initial evidence file,
is **07:05: 60 PASS / 32 FAIL / 1 SKIP / 1 INFO**.
Twenty-one failures are historical look gates. It is not a completion percentage.

- Its six passing tests are editor-context/common tests. `SeaplaneVR.Flight.Smoke`,
  `SeaplaneVR.Input.Pass0Replay` and `SeaplaneVR.Smoke.ChaosLifetime` require a client context.
  `RunTests.ps1` launches the editor commandlet without `-game`.
- The runner only rejects a zero-test report; the text “>= 8” is not an enforced named
  inventory. Later standalone editor evidence has seven passing tests after the audit bridge.
- `FLIGHT.smoke` is an INFO row based on CSV existence and says its result is asserted above.
  The required flight test is absent above.
- `gates/flight_test.json` says PASS for **`SeaplaneVR.Input.Pass0Replay`**, not flight.

**Change:** enumerate required tests by identity and context, run client tests explicitly,
bind each result to its requested filter/map/source and require a fresh flight result.
Missing, skipped, stale and failed required tests must prevent the playable milestone.
Do not substitute a larger arbitrary count for test coverage.

### 3. Capture freshness defect — resolved during the audit

At the initial audit cut, `renders/game/_manifest.json` recorded 2026-09-04 21:02 local
capture time and map `23f3e069…`, while the actual map hashed to
`ec36c09bc1bbe253ea04adc31dfb544f3e2a1b09222a5d4ad0f1342983ea30bd`.
The runner labelled both `LOOK.capture` and `LOOK.capture_age` PASS without enforcing a current
manifest/hash/fresh child result. Those 34/55 look passes were an old-map diagnostic.
Pixel equivalence after collision-only changes did not establish freshness.

Commit `059d7ff` resolves this with the schema-2 source-bound manifest, exact PNG inventory,
rendered-content bindings, fresh child evidence and 13/13 negative-control self-tests. The
08:42 manifest binds current map `ec36c09b…` and the exact three images. The unchanged
34/55 look result is now current evidence of the visual gap, not visual acceptance.

At the initial audit cut, the 07:27 level audit recorded PASS while its bridge header, bridge
source and Python auditor had since changed. The hash check correctly rejected all three.
This finding was resolved during the audit: recovery commit `2acfb6c` and refreshed evidence
`8602ef65…54415` have matching bindings and passing integrity checks (19 integrity,
7 surface and 11 foliage checks). Preserve both repairs; exact client test coverage and
null controls remain in P1.A1 under the live owner.

### 4. The visual quality is still well below the requested references

Inspected the three retained game PNGs and `gates/vr_pair.png`. The latter binds the current
map and confirms the scene/proxy cockpit is visible in two emulated eyes; it is not a headset test.

| Area | Visible gap |
|---|---|
| Cliffs | Repeated horizontal banding and smeared vertical texture; insufficient irregular block forms |
| Water | Pale blue/grey surface, weak turquoise/deep-blue depth separation and bottom detail |
| Vegetation | Repeated tall sparse forms, hard leaf cards and many apparently floating crowns/trees |
| Shore/props | Flat sand, plain timber/tent, weak grounding and crude shoreline contact |
| Cockpit | Checkerboard blockout panel/coaming/frame; no finished close-range interaction environment |
| Exterior | Washed-out ocean/horizon and forest placements that weaken the island silhouette |

The retained [cove](../../renders/game/ue01-cove-from-water.png),
[exterior](../../renders/game/ue02-island-from-sea.png),
[aerial](../../renders/game/ue03-aerial-into-cove.png) and
[stereo](../../gates/vr_pair.png) are diagnostic evidence, not art acceptance.

**Change:** use the seven-row visual review in the reference brief at player viewpoints and
in moving stereo. Prioritize the beach/pier/lagoon/cockpit route during each C/D/E/F/G sweep.
Keep numerical diagnostics, but remove exact image similarity and implied metre scale from
the product's acceptance rules. This is an explicit user-directed criterion change, not a
claim that the old red gates now pass.

### 5. World shape and the flight route need one design

The runbook names a 360 m inlet while the flight envelope allows up to a 450 m water run.
There is no proved obstacle-clearance/abort route, and the current scripted motion collides
with the island safety proxy. The mooring is also 15 m beyond the pier end, which is not a
boardable contact arrangement.

**Change:** export a connected beach/pier/boarding/mooring route and a departure corridor
sized from measured takeoff performance, wingspan, draft, turns and climb/abort clearance.
Reshape or enlarge the lagoon/exit when needed. The goal is to fly out of the lagoon; do not
hard-code “taxi to open sea before takeoff” or preserve a narrow photographed opening.
No safety collision should be deleted merely to make a failing route pass.

### 6. Runtime-contract drift needs correction before more flight tuning

`CalculateCustomPhysics` dereferences `USeaplaneAircraftDataAsset` and invokes hydro/subsystem
objects. That conflicts with spec §9.4's immutable POD-only callback and fenced teardown.
The test deadline uses wall time while the pilot uses world time. Treat both as implementation
debt, not confirmed crash diagnoses. P1.H must establish the spec's data flow and test clock
before relying on tuning measurements.

The state queue also said fixed 120 Hz while the plan/config/spec use a **maximum**
`1/180 s` synchronous substep with at most four substeps. This is not fixed-rate 180 Hz.
Preserve the spec, record actual deltas, and test invariance at 60/90/120 render FPS.
The runbook's 5 m / 1 m/s mooring shortcut and noncanonical action names also conflict with
the spec; use the existing 0.5 m / 15-degree / below-0.5 m/s capture contract and §10 actions.
Expanding §10.2's left/right and up/down pairs yields **20** action assets, including Menu;
the plan/state's “19 actions” was an off-by-one documentation error. The revised spec lists
each action explicitly. Device acceptance also requires the full spec's per-thread percentile,
worst-view, matched Shipping/instrumented-build and 45-minute soak conditions; shorter
diagnostic runs do not replace them.

### 7. Performance and hardware remain open gates

The second accepted camera-sequence run at 4000×2040 emulated stereo recorded GPU median
**20.907 ms**, render median **19.536 ms**, frame p99 **22.595 ms**, and game median
**0.865 ms**. The proxy limits are 8.075 / 5.95 / 9.4435 ms respectively; the runtime spec's
device GPU budget is 9.5 ms. These numbers are diagnostic and have not been calibrated to
PSVR2's actual recommended eye dimensions.

No current packaged-flight denominator, compositor timing or completed user headset checklist
exists in the evidence inspected. Driver/HMD state is historical; this audit did not probe the
device or update the driver.

Do not infer GPU offenders from instruction counts alone. Calibrate comparable material-domain
statistics against a minimal baseline and correlate them with a valid trace before treating
the provisional instruction caps as achievable. The target remains the finished scene inside
the documented frame budget.

Sony still lists eye tracking, adaptive triggers and advanced haptics as unavailable on the
supported PC path; realistic controls must use interaction/physics response, with basic rumble.
See [Sony's PC feature comparison](https://www.playstation.com/en-hr/support/hardware/ps-vr2-console-pc-difference/).
The configured Forward/MSAA approach remains consistent with
[Epic's XR guidance](https://dev.epicgames.com/documentation/unreal-engine/xr-best-practices-in-unreal-engine?lang=en-US);
that guidance does not guarantee this content meets the budget.

## Revised execution order

Scope resolution after the audit: the user confirmed on 2026-09-05 that Unreal is the only
playable game runtime. Blender may author assets, and Blender MCP / Unreal MCP are requested
for asset/scene changes. The earlier Unity scope question is resolved; no Unity build is due.

The eleven-track/pass structure and three-cycle cap remain. Exact work order belongs in the
runbook; the live queue records ownership, cycles and evidence.

1. **Finish P1.A1 evidence repair.** Preserve level-audit recovery and capture freshness; fix
   remaining null controls and exact client test coverage, then report the actual red baseline. A truthful
   harness can pass its own controls while product gates remain red.
2. **P1.B: one rebuildable, navigable world.** Resolve the importer, prove repeatability, connect
   shore to cockpit, and establish the departure corridor. Preserve the artistic freedom to
   change island size and shape.
3. **P1.C–F: the base visual experience.** Sweep light, surfaces, water and vegetation at the
   actual player route. Address floating foliage, cliff repetition and pale water; measure cost.
4. **P1.G–H: correct aircraft and working flight.** Fix units/materials first; establish safe
   physics data flow, stable float-to-flight transition and a measured lagoon departure.
5. **P1.I–J: shore-to-flight integration.** Persistent tracked character, locomotion, boarding,
   calibration, Sense controls, recoveries, return/exit, then a current package.
6. **P1.K and the device checkpoint.** Profile a valid route, optimize measured costs, and obtain
   a real PSVR2 acceptance run. Continue the breadth-first art/comfort refinements through P2/P3.

A parked item keeps the work moving; it does not satisfy a required user outcome. A pass tag
records progress. “Playable” requires the packaged journey in PSVR2. “Finished” requires that
journey, final visual approval, current tests/package and device performance, with no required
outcome merely parked.
