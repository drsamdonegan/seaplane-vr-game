# Shore, boarding, seated controls and exit: runtime gap audit

Status: source/evidence inspection only. Recommendations below are unimplemented and untested.
No engine, MCP call, test, configuration mutation or source change was performed. This report
is the only file written for this task, in the isolated asset worktree.

The current game is a seated aircraft diagnostic. It does not yet implement the requested
shore → approach → board → sit/calibrate → operate cockpit → fly → return → exit journey.
Improved aircraft visuals alone cannot close the player, collision, input and tracking gaps.

## Roots, authority and evidence limits

- `G` = `C:/Users/User/Desktop/seaplane-vr-game` (inspected source and retained evidence).
- `A` = `C:/Users/User/Desktop/seaplane-vr-assets-mcp` (this report only).
- `S` = `C:/Users/User/Desktop/Seaplanes` (canonical product/runbook/state).
- `E` = `C:/Program Files/Epic Games/UE_5.8/Engine` (installed engine source).
- `R` below abbreviates `G/unreal/SeaplaneVR/Source/SeaplaneVR`.

Observation identities were collected at `2026-09-04T23:34:55Z` (2026-09-05 local date).
The latest inspected runtime contract requires a persistent possessed character and an
independent aircraft actor. The comment in `R/Public/Flight/SeaplaneAircraft.h:21` describing
the aircraft pawn as permitted in Pass 0–1 is stale: `S/docs/goals/GAME-RUNBOOK.md:635` requires
the migration during P1.I. Its six ordered sub-items each retain the <=3-cycle cap.

No new live map, collision sweep, pose sample, packaged launch or physical PSVR2 test was
performed. Absence claims concern the searched project source, named input assets and active
C++ boot route, not a forensic inspection of every unrelated binary Blueprint.

## Observed runtime route

| Stage | Current implementation and evidence | Consequence |
|---|---|---|
| Public boot | `G/Config` means `G/unreal/SeaplaneVR/Config`. `DefaultEngine.ini:2–5` selects `L_Island`, global `SeaplaneVRGameModeBase`, and default-map `LocalMapOptions=?game=/Script/SeaplaneVR.SeaplaneFlightGameMode`. `G/scripts/game/launch.ps1:1–3` supplies no map. | Default play selects the flight diagnostic game mode. Explicit diagnostic URLs in `perf_probe.ps1:93` and `vr_pair_check.ps1:111` also select it. |
| Pawn and possession | `R/Private/Core/SeaplaneFlightGameMode.cpp:19–23` sets `DefaultPawnClass=ASeaplaneAircraft`. `RestartPlayer():33–76` spawns/possesses that pawn at the mooring, resets it and requires its camera to be attached to its seat origin. | There is no shore player or persistent character owner. The current boot PASS explicitly validates the architecture being replaced. |
| Mooring position | `DefaultGame.ini:11–15` and `G/scripts/game/game_tunables.json:21–31` place the aircraft 15 m beyond the frozen bundle pier end, at `(-686.619,-2056.375,-3.333)` cm, yaw `117.242°`. | This is an offshore diagnostic spawn, not a demonstrated reachable boarding position. No physical mooring constraint is implemented in project source. |
| XR hierarchy | `SeaplaneAircraft.cpp:66–94`: simulated `PhysicsBody` → `SeatTrackingOrigin` at `(90,0,105)` cm → HMD camera and left/right Grip motion controllers. Actor tick is disabled at line 64. | Tracking inherits the Chaos scene attachment. There is no independent `Capsule → VROrigin` or PostPhysics seat-follow owner. |
| Hand representation | `SeaplaneAircraft.cpp:96–111` creates 6 cm spheres, NoCollision, no overlap events. | These provide pose visuals only. No near-grab detection, Aim-pose UI pointers, hand ownership or control constraints exist on this route. |
| Input | `SeaplaneAircraft.cpp:258–309` loads seven actions and `IMC_Gamepad`, then binds aircraft methods. `make_input.py:30–63` creates only gamepad/keyboard mappings. | No on-foot, cockpit, UI or global context state machine and no observed Sense mapping set. |
| Exit/recovery | `SeaplaneAircraft.cpp:332–345` stops the pilot, zeroes velocities, teleports the aircraft and zeroes five router fields. | Reset does not restore a character, floor basis, collision/movement state, hand ownership or input epoch. No normal exit transition exists. |

`gates/boot_check.json` retains PASS for this flat diagnostic route; its scope note explicitly
says visible legacy-pier alignment remains blocked by P0.B2. `gates/input_contract.json` retains
PASS for exactly seven actions and twenty mappings. `gates/input_replay.json` retains PASS for
the Pass-0 replay. None of these reports certifies the requested journey or real Sense input.

## Highest-priority gaps

### 1. Player ownership and transition state are absent

`R/Public/Flight/SeaplaneAircraft.h:26` derives from `APawn`. Searches of project source found
no `AVRExplorerCharacter`, `UVRVehicleTransitionComponent`, on-foot CharacterMovement flow,
boarding/exit states or mooring component. The minimal replacement must keep one character
possessed from shore to seat and back. The runtime contract at lines 535–555 explicitly makes
the independent aircraft an `AActor`; do not add a second live tracked rig to work around it.

Source consumers that must migrate with ownership include the current game mode, aircraft
input bindings and the replay test. `InputContractTest.cpp:200–210` currently spawns and
possesses the aircraft. `FlightSmokeTest.cpp:74` merely spawns it; preserve that independent
physics test when removing pawn ownership. Update boot/screenshot checks to inspect the new
production character rather than preserving their obsolete camera-parent assertions.

### 2. A solid runtime box occupies the lower cockpit

`SeaplaneAircraft.cpp:66–75` creates a simulating `UBoxComponent`; `ConfigureMass():224–229`
sets its half extents from `SeaplaneAircraftDataAsset.h:21`: `(4.1,0.6,0.7)` m. Its local solid
volume is therefore X ±410, Y ±60, Z ±70 cm. The authored runtime pivots at lines 52–55 put
the seat `(90,0,25)`, stick `(130,0,52.5)` and throttle `(120,45,55)` cm inside this volume.
The eye reference at Z 105 cm is above the box; the finding concerns the lower cockpit and
controls, not a claim that the eye itself is inside it.

`AttachVisualParts():243–248` attaches all imported visual meshes with NoCollision. The seven
proxy cockpit cubes also have NoCollision at lines 117–135. Opening the render hull, or
authoring better UCX on an imported visual mesh, does not change this root-box collision.
`scripts/aircraft/build_s21.py:179` additionally exports `UCX_Hull` as one solid box in the
old source, but runtime currently ignores that mesh's collision altogether.

The box uses `PhysicsActor`, whose installed definition at `E/Config/BaseEngine.ini:3113` is
QueryAndPhysics with object type PhysicsBody. The project's named `AircraftBody` channel is
not used by this component. Current COLV policy also blocks PhysicsBody, so changing object
type alone must not be presented as a navigation or physics repair.

Recommendation: retain a separate simple simulation representation and explicitly designed
traversal/hand query geometry that leaves the cockpit and access route usable. Reconcile its
collision responses with the new character and controls. Do not derive final mass/inertia
from prettier render topology, disable island safety collision, or fake a clear cockpit by
making the player ignore every relevant world obstacle. During seating the character capsule
is disabled by contract; hand/query access and safe approach/exit still need genuine space.

### 3. Tracking calibration currently resets the runtime globally

`ConfigureSeatedTracking():178–205` chooses `EHMDTrackingOrigin::Local` and calls
`ResetOrientationAndPosition(0, OrientationAndPosition)` when a headset is connected/enabled.
`OnRecenter():326–330` repeats that path. There is no standing → sit → confirm capture,
`T_TH0`, bounded seat adjustment, floor preservation or external-reference-space rebase.
Emulated stereo disables HMD lock and uses identity camera transform at lines 186–195; it
cannot expose non-zero tracking offsets or certify the calibration math.

Installed engine facts constrain the repair:

- `E/Source/Runtime/HeadMountedDisplay/Public/HeadMountedDisplayTypes.h:79–87` provides
  `Local`, `LocalFloor` and `Stage`; the latter two may fall back to Local. Record the observed
  supported origin and maintain explicit floor calibration for fallback rather than assuming
  an enum selection proves a usable physical floor.
- `E/Plugins/Runtime/OpenXR/Source/OpenXRHMD/Private/OpenXRHMD.cpp:893–957` performs recenter;
  with Local space it rebases Z to current head height, while other branches use zero Z.
  Reusing the current seated Local reset for on-foot play would not preserve a floor basis.
- The same file at lines 4223–4235 handles reference-space changes and broadcasts
  `FCoreDelegates::VRHeadsetRecenter`. This is an observed notification path to investigate,
  not proof that every headset/runtime event timing or pose-validity case already works.
- The project's diagnostics `OnEvent()` at
  `SeaplaneVROpenXRDiagnostics/Private/SeaplaneVROpenXRDiagnostics.cpp:162–177` only handles
  interaction-profile changes. No runtime transition owner consumes recenter/focus events.

Explicit user calibration and an external SteamVR/OpenXR reset must remain different actions:
the first intentionally maps a comfortable current pose to the seat reference under fade;
the second preserves the previous world head pose while rebasing the changed tracking space.

### 4. Semantic input and physical controls are missing

Current action names are `IA_Pitch`, `IA_Roll`, `IA_Yaw`, `IA_Throttle`, `IA_Reset`,
`IA_EngineToggle`, `IA_Recenter`. Only three shared canonical names already exist
(`IA_Throttle`, `IA_Reset`, `IA_Recenter`); this is not the spec's twenty-action set.

Create the exact names/types and contexts at runtime-spec lines 779–815. In particular, keep
`IA_GrabLeft/Right` and `IA_UseLeft/Right` Axis1D; add the separate move/turn/teleport actions,
`IA_FlightPitchRoll`, `IA_FlightYaw`, trim, quick-start, moor, exit and menu. Do not invent
`IMC_Sense` or alternative action names. Aim poses and grip poses are separate inputs.

The retained host probe at
`unreal/SeaplaneVR/Saved/Gates/G2_PSVR2_OPENXR/g2_host_probe.json` is dated
`2026-08-29T10:30:53Z`: SteamVR was the configured OpenXR runtime, but
`readyForPhysicalG2=false`, missing `PSVR2HmdOrAdapter`. This is historical evidence, not a
current device-state claim. No verified physical profile mapping was found in the active
seven-action generator. Bind device-specific keys only after the actual profile/value probe
required by the runbook. A keyboard/gamepad pass must not be labelled a Sense pass.

`FlightInputRouterComponent.h:17–35` is currently five mutable values with clamping. There is
no source arbitration, event sequence/epoch, grip ownership, dead-zone calibration, stale
input invalidation, overflow detection or safe-transition acknowledgement. Throttle input at
`SeaplaneAircraft.cpp:315–318` adds `0.02` per Triggered callback, independent of delta time;
the replay at `InputContractTest.cpp:281–284` only expects a single +0.02 step. A realistic
rate-controlled fallback must be time-based; a physical throttle should publish an absolute
mechanical value and retain that value on ordinary release per contract.

### 5. Focus loss and context ownership have no runtime safety path

`SetupPlayerInputComponent()` guards duplicate *mapping context* installation with
`HasMappingContext`, but it binds callbacks on every invocation. No project owner tracks
binding handles, removes state contexts, or asserts exclusivity and exactly-once transitions.
This is missing verification/lifecycle logic, not an observed claim that the present engine
automatically duplicates callbacks on each restart.

Pitch/roll/yaw bind Triggered and Completed, with no explicit Canceled/focus-loss neutral path;
the current router has no epoch. `SeaplaneFlightModelComponent.cpp:48–54` copies the values
before physics, then the callback still dereferences Data/Hydro UObjects. Its `EndPlay():84–88`
sets only an active flag. Implementing safe boarding/recovery cannot add concurrent queue
clears or constraint/reset operations inside this callback. It depends on the contract's POD
bridge, acknowledgements and fenced teardown from P1.H/spec §9.4.

## Smallest implementable journey slice — proposal

This is an implementation breakdown inside P1.I/J after the required B/G/H prerequisites;
it does not change runbook track order or claim to solve the parked flight model.

1. **One player and one aircraft.** Add the specified `AVRExplorerCharacter`, player controller
   and transition component. Move HMD, Grip controllers, Aim pointers and hand visuals under
   the character's sole VROrigin. Convert aircraft ownership to the independent actor API.
   Default boot starts that character at a surveyed/exported `beach_spawn`; spawn one aircraft
   at a reachable docked pose. Keep an explicit seated diagnostic option on the same rig.
2. **Reach the entry.** Implement teleport plus snap turn as the default comfort route, with
   required smooth traversal retained for L1 acceptance. Reconcile room-scale capsule motion,
   preserve physical vertical motion, validate floor/surface and obstacle clearance. Add
   approach/step/seat/exit markers to the authored aircraft contract; old `s21_params.json:18–24`
   contains Seat/Eye/Stick/Throttle/Mooring only, with no approach or exit markers. Do not
   silently reinterpret SOCKET_Seat/Eye as the new canonical socket contract without an
   explicit import/data migration. Resolve the current 15 m offshore placement.
3. **Board and calibrate while moored.** Reject duplicate/invalid requests, release grips,
   neutralize movement and advance the input epoch through the bridge. Fade, save movement,
   capsule and floor state, disable character movement/collision, enter SeatedCalibrating and
   wait for a valid stable sit/confirm pose. Capture seated T_TH0 only at confirmation.
4. **Follow a moving seat and operate controls.** An owned PostPhysics transition/presentation
   path follows the completed aircraft pose without any scene attachment. Implement one
   physical stick and throttle, deliberate engine/quick-start action and thumbstick rudder
   fallback through the same semantic router. Control grab offsets prevent snapping;
   hysteresis and release behavior are explicit. Defer fancy hands, not functional controls.
5. **Exit, reboard and interrupt safely.** At moored/safe speed, choose a swept, floor-valid
   exit. If both exits are blocked, remain seated with an explanation. Restore capsule,
   movement mode/tick, floor-based VROrigin and contexts exactly once under fade. Tracking
   loss, crash and reset share one teardown/recovery path, with deliberate valid-pose resume.
6. **Integrate actual flight.** The above can first be validated at the dock and against
   controlled moving/banked pose inputs. It is a transition milestone, not G-JOURNEY. Release
   the mooring and run real takeoff/return only after the H flight and J mooring contracts pass.
   G-JOURNEY requires the three automated full routes and the current packaged Sense/HMD run.

All future scene/input-asset mutations use serial Unreal MCP operations under the engine
owner, and authored aircraft changes use Blender MCP. C++ changes still require the editor
target build and focused automation; this report does not schedule or launch them.

## Seat and floor equations to preserve

Use the runtime spec's Phase 10.2 column-vector convention, with unit scale throughout:

```text
T_WC    = T_WP * T_PBase
T_WT    = T_WP * T_PEye * inverse(T_TH0)
T_CVRO  = inverse(T_WC) * T_WT
T_WHead = T_WT * T_TH
T_WCtrl = T_WT * T_TC
```

At capture, head pose must equal the adjusted seat-eye reference; subsequent head/controller
motion is applied exactly once by normal tracking and late update. Never copy aircraft/stick
rotation into Camera rotation. Use an explicit PostPhysics prerequisite on the completed
aircraft presentation/physics output, not the current PrePhysics telemetry snapshot.

For an external reference-space change, preserve cached last-valid world head pose:

```text
T_WT_new  = T_WHead_old * inverse(T_TH_new)
T_TH0_new = inverse(T_WT_new) * (T_WP * T_PEye)
```

On foot, preserve the physical floor and head-above-floor offset while reconciling capsule
movement; do not copy seated Local-space height rebasing into that path. On exit restore the
saved on-foot floor calibration and validate the intended exit head pose relative to the new
safe capsule/floor, rather than retaining the seated compensation as another offset.

Implementation trap: `E/Source/Runtime/Core/Public/Math/TransformNonVectorized.h:22–23` says
Unreal `A * B` applies A first, then B. That differs from the written column-vector convention.
Use named composition helpers and non-commuting rotation/translation tests; do not transcribe
the displayed equations directly into FTransform multiplication and assume equivalent order.

## Focused tests to add after implementation — none run here

| Proposed test group | Required observation |
|---|---|
| Boot/ownership | One persistent possessed character, one unpossessed aircraft actor, exactly one active camera/controller rig; default beach spawn on a valid floor; repeated restart does not duplicate actors or bindings. |
| Non-zero seated HMD offset | Standing approach followed by lower seated confirmation, lateral/fore-aft offset and non-zero yaw. At confirm, world head equals adjusted seat eye; later tracking offsets affect HMD and both hands exactly once. Keep WorldToMeters 100. |
| Transform order/seat follow | Translated, yawed, pitched and banked aircraft with non-identity T_TH0; compare transformed points and rotations against the contract equations. Verify completed PostPhysics pose, no root attachment, no double follow/late update, including a hitch. |
| Floor-preserving recenter | LocalFloor/Stage where supported and an explicitly calibrated Local fallback. On-foot recenter preserves floor/head height; explicit seat calibration intentionally remaps to seat; external recenter preserves world head/controller pose. Repeat after exit and focus regain. |
| Invalid transitions and safe exit | Reject airborne/moving/unsafe attitude, absent target, invalid tracking, duplicate board and prop hazard. Prefer clear left/right exit, reject unsupported floor, stay seated if both blocked, exercise explicit recovery. Restore collision/movement/ticks/context exactly once. |
| Repeated transitions | 100 automated board/exit cycles with varying tracking offsets: no reference drift >1 mm/0.05 degrees, no persistent calibration leakage, no orphaned attachment or subscriptions. |
| Input ownership and no double binding | Assert only the state owner changes contexts; OnFoot and Cockpit never coexist. Repeat restart/board/focus/exit; one engine/exit edge fires once, active callback count is stable, held keys do not become an unintended fresh grab, removed contexts cannot drive flight. |
| Controls/source arbitration | Grip threshold and hysteresis, both hands and handedness, grab offset, pitch/roll sign/clamp, throttle position retained on release, stick return policy, physical/fallback equivalent commands. Rate-based fallback is independent of render rate. |
| Focus and epochs | Invalid HMD/controller, lost focus and reference reset while docked/taxiing/banked: neutral/safe hold under fade, no stale edge consumed, deliberate re-grab/resume, bounded queue overflow fails loudly, no consumer-owned storage reset from the game thread. |
| Journey integration | Three beach → approach → calibrate → controls → unmoor → takeoff → return → moor → exit runs on current content; archive route/transition evidence and exact test identities, then a current packaged Sense/HMD run. |

The current `InputContractTest.cpp:321–328` verifies only a recenter callback count; it does
not test tracked poses or floor height. Its reset checks and live-key route remain useful
regressions but must migrate to the new owner. New world/input tests must run in their correct
client context and be required by exact identity; an editor-only discovery count cannot pass
the runtime journey. Follow with emulated stereo, then the spec's physical headset tests
(including 25 manual entry/exit cycles). Emulation cannot certify device binding or comfort.

## Source/evidence identities

Paths below are relative to G unless marked S. Hashes identify what was inspected, not a new
test execution. Retained mutable gate files must be hash-matched before reusing this report.

| Path | SHA-256 |
|---|---|
| `unreal/SeaplaneVR/Source/SeaplaneVR/Private/Flight/SeaplaneAircraft.cpp` | `89978f6f0b8e040aa847dc92bf90e5e15aee843210849bd8af8d6103172e29b7` |
| `unreal/SeaplaneVR/Source/SeaplaneVR/Public/Flight/SeaplaneAircraft.h` | `bc60b195883cbd65b3310900a4e677a128d428fd37362e1e2f6bcd4d6892cd9b` |
| `unreal/SeaplaneVR/Source/SeaplaneVR/Private/Core/SeaplaneFlightGameMode.cpp` | `8492488cd07bd9b6d02a7cce12bae81b786832c19695428c60889c43bab9fc26` |
| `unreal/SeaplaneVR/Source/SeaplaneVR/Public/Flight/FlightInputRouterComponent.h` | `a004bd6375bbb6f525cc2482bdae19cb5aa9be3735a56cdc765b4f620a3bcec8` |
| `scripts/game/make_input.py` | `acfcf25a74c81b2cf0ab8e642d5933b62146539da6a96ba857638e87217a045a` |
| `unreal/SeaplaneVR/Config/DefaultEngine.ini` | `a699a41aee806760d36f37a6458e65a694e79bb57f017cd1ac88ffe4b7491806` |
| `unreal/SeaplaneVR/Config/DefaultGame.ini` | `161f9c4512a96bce3f186b788103cbb3a2bc6b6e7772bdac9a0a47710edbf438` |
| `unreal/SeaplaneVR/Source/SeaplaneVRTests/Private/Input/InputContractTest.cpp` | `06c4bdacdf6509eebf5556e3ef6c1cde645eac8f47a667368691169c150d1fd5` |
| `gates/input_contract.json` | `d9fa44fc208084fdf40bce8bf2c04bf8432e036aad067700017ea52fae498642` |
| `gates/input_replay.json` | `121a97b05d7fceeef67333a80e48575c52e3ed989da0aa732bf2b07c3704f4a6` |
| `gates/boot_check.json` | `dfe830c9f5051f992e592dc0f0f15e88d3abce9a5a4465d28ab412b245205900` |
| `unreal/SeaplaneVR/Saved/Gates/G2_PSVR2_OPENXR/g2_host_probe.json` | `07564b603d232f2779589ed4c24f38440a1bec5bc4f6ff5cb5a5d08320ed8359` |
| `docs/PSVR2_UNREAL_IMPLEMENTATION_PLAN.md` | `55922ec9bcc9c9895260b5cabc0d0617e14a2556c1f93b60c8b6ee9bec93855a` |
| `S/docs/goals/GAME-RUNBOOK.md` | `0873309473378f46875148b82d032a0894054da5190fff5a7fbddb041c4add45` |
