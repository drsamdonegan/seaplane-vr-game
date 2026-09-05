# P1.I isolated shore / boarding source spike

Status: **isolated UE 5.8.2 editor-target build PASS; two focused automation tests PASS; no
asset mutation or product gate pass**. Prepared in `C:/Users/User/Desktop/seaplane-vr-boarding-spike`, branch
`codex/p1i-boarding-source`, from `259744d040dcb7f12b0ea7742f9ca8dabb9751ed`.
The main G checkout, asset A worktree and route worktree were not edited by this task.

This implements a bounded dock transition path for review against the
[runtime contract](../PSVR2_UNREAL_IMPLEMENTATION_PLAN.md) and
[boarding gap audit](2026-09-05-boarding-runtime-gap.md). It does not claim a playable
packaged journey or PSVR2 device binding. The reference photographs remain style and rough
shape guidance; this work does not introduce an island scale requirement.

## Source delivered

| New source | Behavior and boundary |
|---|---|
| `SeaplaneJourneyAircraft` | Independent `AActor`, with no camera, controllers, possession, input contexts or scripted pilot. Reuses the existing `USeaplaneFlightModelComponent`, hydrodynamics and router; no force model was copied or changed. The explicit fixed-world dock constraint is a transition fixture, not production mooring. |
| `VRExplorerCharacter` | One persistent possessed `ACharacter`; Capsule → VROrigin → HMD, LeftGrip/RightGrip, LeftAim/RightAim. Smooth on-foot input, snap turning and swept roomscale capsule containment; head/camera tracking is never overwritten. |
| `USeaplaneSeatFollowComponent` / `SeaplaneSeatMath` | Explicit PostPhysics aircraft tick prerequisite; unit-scale seat/base/eye transforms use the documented Unreal multiplication order. There is no scene attachment or second vehicle anchor. |
| `JourneyInputConfig` | Exact 20 semantic action names and types, six context identities and a Reset Hold trigger required. The explorer owns context changes, keeps on-foot/cockpit exclusive, and removes its bindings/contexts on teardown. No Sense keys are invented. |
| `SeaplaneJourneyGameMode` | Opt-in map-owned mode. Defers readiness until map actors finish BeginPlay; refuses legacy aircraft pawns, duplicate explorers, absent independent aircraft, incomplete input configuration and unsupported PlayerStart capsule. Does not change the default map/game mode or existing diagnostic test URLs. |
| `SeaplaneSeatMathTest.cpp` | `SeaplaneVR.Journey.SeatTransformContract` and `SeaplaneVR.Journey.AnalogReleaseContract` automation: translated/banked aircraft, nonzero HMD and both controller poses, wrong-order negative fixture, reference reset, rigid-transform rejection, repeated solve drift and raw analog release guards. **Both PASS in isolated NullRHI editor automation; not added to required_tests.json.** |

Approach → Boarding fades out and saves on-foot movement, collision and floor basis. Boarding
requires a valid reviewed setup, a live fixed-world dock constraint, speed ≤20 cm/s, angular
speed ≤3°/s, attitude within 8°, engine off, zero throttle and reachable approach position.
The capsule stops affecting physics and becomes non-colliding only for seat following.
SeatedCalibrating remains faded/neutral; the user must sit comfortably, remain stable for
0.5 seconds within 2 cm / 2°, and make a new Use Right press. Only that confirmation captures
the transient HMD calibration. Standing approach never becomes the accepted seat neutral.

Seated uses right Grip for the stick and left Grip for throttle, with configurable reach,
travel and analog acquire/release thresholds (0.75 / 0.25). Acquisition stores the grab
offset; physical controls take priority over fallback axes. Stick release returns to
fallback/neutral, throttle release retains position, and fallback throttle integrates a
rate using DeltaSeconds. Hand reach checks the authored query collider, including panel
occlusion, instead of silently reaching through the old solid force box. QuickStart is a
single semantic edge and yaw uses the normalized fallback action.

The aircraft accepts a single explorer owner, monotonically increasing input epoch and frame
sequence, and finite normalized values. Completed/Canceled callbacks explicitly zero their
values. Focus/tracking loss releases ownership, neutralizes controls, fades, disables foot
movement, requires stable valid tracking and deliberate resume/re-grab. Runtime recenter uses
the cached world head to rebuild the tracking basis; explicit seated calibration is a separate
transition. Only the tracking-space floor plane and bounded seat adjustment participate;
the seat neutral is never saved between sessions.

Exit rechecks aircraft safety after fade and tries left/right destination capsule sweeps
onto supported floor. It does not sweep a standing capsule from SeatBase, which would begin
inside the seated hull. No aircraft/world blocker is omitted from those destination queries.
Both blocked exits keep the player seated. A successful intentional transfer under fade
removes the follow prerequisite, clears the seat basis/epoch, reconstructs the on-foot floor
offset at the safe destination and restores movement/collision/tick before fading in.

## Collision and asset integration are required before use

The existing flight hull is a solid 410 × 60 × 70 cm half-extent box. It cannot also represent
an open cockpit. The candidate retains the physical box, mass, damping and force components,
changes only its Pawn/Camera responses to Ignore, and requires a separate **query-only**
simple collider that blocks Pawn/Camera/Visibility with a real cockpit opening and support.
It must never be welded into the flight force body. No collider or visual asset has been
authored by this task; the reviewed-clearance flag defaults false and there is no automatic
approval. The interim per-component response setup should become the reviewed named
`AircraftBody` / traversal / cockpit-query collision contract during integration.

Author/inspect through serial Unreal MCP under the engine owner:

1. A dedicated integration map or deliberate isolated copy with a clear, supported beach/pier
   PlayerStart and exactly one journey aircraft. Do not place it alongside the legacy flight
   pawn. Author the explorer BP, input configuration and state/calibration prompts; the C++
   prompt event alone is not visible UX.
2. Reuse the current flight data asset. Compose accepted non-colliding aircraft visual parts
   in the journey BP. Add the separate reviewed traversal collider with an opening and no
   mass contribution. Sweep the real player capsule and query hand/head clearance in engine.
3. Bind approved, physics-relative centimetre transforms for seat base, eye, approach, both
   floor exits, stick and throttle. Resolve Blender Y-left versus runtime Y-right from actual
   import readback. In particular, the historical throttle Y sign mismatch must not be copied
   into a hand-control anchor. All transforms must be finite and unit scale.
4. Create the canonical 20 actions and six contexts through MCP, retaining Axis1D Grip/Use.
   Assign global Use Right/Menu/Recenter recovery affordances and the UI calibration binding;
   verify context consumption/priorities rather than assuming action existence establishes
   reachability. Probe the connected Sense interaction profile before authoring its bindings.
5. Enable the fixed-world fixture only for dock transition testing. Build the appropriate
   editor target and run focused new automation before entering the integration map; retain
   existing flight/diagnostic regressions. Then exercise actual runtime pose/context tests,
   fresh stereo and physical HMD/Grip/Aim evidence.

## Explicit gaps before P1.I / G-JOURNEY acceptance

- The editor target compiled and linked on build cycle 2/3; both focused automation tests passed.
  Tick ordering, Blueprint readiness, constraint
  initialization, floor/collision, input asset mappings and actual camera/controller late
  update require engine tests. The source report cannot certify any of them.
- This is single-player, HMD-required and dock-fixture-only. The source has no unmoor/re-moor
  path, propeller RPM/coast-down hazard proof, crash recovery, production pause/trim safe-hold
  policy, takeoff/return integration, reset barrier or packaged journey.
- The epoch/sequence check is game-thread ingress only. The inherited mutable router remains
  the existing flight component's backend. It is **not** the spec's bounded SPSC continuous /
  edge command transport, producer arbitration or physics reset handshake. Replace that
  boundary before production threaded/input acceptance; do not add another writer meanwhile.
- Teleport aim/commit, trim, MoorToggle, Reset recovery and general Use Left interaction are
  declared canonical actions but intentionally log unimplemented use in this slice. There is
  no pedal animation, mechanical cockpit animation, live gauge feedback, throttle detents,
  handedness swap or persisted preference UI. QuickStart is the diagnostic engine boolean,
  not realistic startup operation.
- Focus loss uses immediate neutral/engine-off, not the final timed held-controller blend or
  safe airborne pause. Reference-reset handling uses the engine event; focus-regain pose
  discontinuity classification and hardware-specific reset timing remain to implement/test.
  A floor-tilt-changing reference reset fails closed and needs explicit calibration recovery.
- A reviewed flag and simple-collision presence are preconditions, not independent geometry
  evidence. The two exit destinations need actual floor/support tests, no head clipping and
  blocked-side alternatives; no traversal path or current map asset is certified here.
- Default boot and existing legacy test counts retain their prior meaning. Only after the
  separate journey tests pass should the engine owner deliberately migrate the default mode,
  migrate legacy possession assumptions and update exact required test identities.

## Host verification

`python scripts/game/boarding_source_check.py --output docs/audits/2026-09-05-boarding-source-spike-checks.json`
passed **38/38 structural/source checks**, including eight in-memory negative mutations
(missing Aim, wrong transform order, accepted stale epoch, non-neutral Canceled value and
renamed semantic action, processed-zero release, collider auto-weld and input rebind without
resume). Eight load-bearing legacy source/config/manifest files match the
base git contents after CRLF normalization. The report binds exact on-disk SHA-256 hashes of
the candidate sources, checker, proposed automation and preserved inputs.

Installed UE 5.8 headers/implementation were read for FTransform composition, current HMD
pose/origin/focus APIs, Grip/Aim controller tracking, input binding removal/context options,
constraint validity and game-mode startup. The host report is source-level evidence only.
A subsequent authorized isolated build and two focused automation tests passed, as recorded in
[the build audit](2026-09-05-boarding-build/audit.md). Live journey and headset proof remain absent.
No product gate is promoted.

## UE 5.8 source self-review

The follow-up review corrected concrete issues before any engine build:

- `bIgnoreAllPressedKeysUntilRelease` is documented for Boolean actions only. Axis1D Grip/Use
  now require known raw mapped key release after a later stable input frame. Canceled or
  processed zeros and freshly flushed keys cannot re-arm a held grip or confirmation.
- Explicit seated recenter retains its previous calibration until fade-out and a new sitting
  confirmation finish. Failed control claims remain faded; a reference reset uses the frozen
  previous world head/floor basis after stable recovery. Nonrigid solved seat output is rejected.
- Traversal collision explicitly disables the static-mesh component's default auto-weld and
  readiness rejects it if re-enabled, preventing query geometry from changing the force body.
- Input setup reapplies startup fade after possession, because BeginPlay can run before a
  player camera manager is available. A later live input rebind requires deliberate resume.

Installed primary source reviewed: EnhancedInputSubsystemInterface.h (Boolean-only held-key
option), PlayerInput.h / KeyState.h / PlayerInput.cpp (raw key states and flush flag),
StaticMeshComponent.cpp (default auto-weld), Pawn.cpp (input setup after possession), and
the HMD/camera, constraint, transform and game-mode APIs listed above. Actual controller
disconnect/reconnect timing, input mapping consumption and fade/late-update behavior still
require engine and physical headset checks. The exact 13-file payload and dependencies are
listed in [the integration manifest](2026-09-05-boarding-integration-manifest.md).
