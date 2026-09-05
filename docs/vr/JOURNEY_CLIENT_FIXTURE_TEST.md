# Authored client boarding fixture test

`SeaplaneVR.Journey.ClientBoarding` is a new client-only test candidate. It has not been compiled or executed. It requires the merged boarding/runtime checkpoint `0226ddbf`, canonical journey input assets and root's native prompt implementation (`2c8d5c3`, integrated in G as `7bc4ff3`). Its only code is a new test translation unit. Existing runtime files, required-test manifests and canonical tests remain unchanged.

Use a separate authored fixture map, for example `/Game/SeaplaneVR/Maps/L_JourneyClientFixture`. The production shore start must remain on the shore; this test intentionally does not exercise the 43.7 m route to the berth. Author all assets and scene objects through Unreal MCP, save them, and verify them after reload before executing the client.

Required fixture:

- Production `ASeaplaneJourneyGameMode` with its native prompt HUD, exactly one independent `ASeaplaneJourneyAircraft`, one possessed `AVRExplorerCharacter`, and one flight component. No legacy aircraft pawn, duplicate rig or competing pilot.
- Exactly one supported `APlayerStart`, tagged `JourneyClientStart`, with both its location and the spawned capsule within `ApproachReachCm` of the reviewed approach. The test never spawns an actor, teleports a pawn or changes a transform to create this condition.
- Authored aircraft data, unit-scale physics body, reviewed seat/eye/approach/exit/control transforms and separate query-only simple traversal collision with a real cockpit opening. The broad force box is not traversable cockpit collision. The fixed berth must be installed, engine stopped, throttle zero and the actor within the existing motion/attitude guards.
- The saved `DA_JourneyInput` and all 20 semantic actions and six contexts, including one `F -> UseRight` mapping in `VRGlobal`, plus the desktop `S -> positive pitch` mapping. Default assets authored after the class CDO loads require a fresh client/reload; absence is a failed prerequisite.
- Root's native prompt layer/HUD present and a fresh initial suspended state with a nonempty persistent message and full camera fade. The prompt's logic is checked; actual rendered pixels and legibility need separate visual inspection.

The client must be a real rendered foreground window with viewport focus. Leave the mouse still and F/S released. The test waits up to 20 seconds for real focus and never synthesizes activation delegates, changes private focus/tracking state or sets the viewport focus. Losing focus after the probe begins fails the run. This limitation is deliberate: a hidden NullRHI process cannot establish this player-input prerequisite.

With no other engine owner and a fresh run ID/report directory, the exact native command line is shown below in Windows Command Prompt syntax. An execution wrapper must preserve the quoted ExecCmds, TestExit and path values.

```bat
"C:/Program Files/Epic Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor.exe" ^
  "C:/Users/User/Desktop/seaplane-vr-game/unreal/SeaplaneVR/SeaplaneVR.uproject" ^
  /Game/SeaplaneVR/Maps/L_JourneyClientFixture?game=/Script/SeaplaneVR.SeaplaneJourneyGameMode ^
  -game -flat -NoHMD -windowed -ResX=1280 -ResY=720 -nosound -nop4 ^
  -SeaplaneJourneyFixtureMap=/Game/SeaplaneVR/Maps/L_JourneyClientFixture ^
  -SeaplaneJourneyRunId=journey-board-001 ^
  -ExecCmds="Automation RunTests SeaplaneVR.Journey.ClientBoarding;Quit" ^
  -TestExit="Automation Test Queue Empty" ^
  -ReportExportPath="C:/Users/User/Desktop/seaplane-vr-game/gates/journey-board-001/report" ^
  -abslog="C:/Users/User/Desktop/seaplane-vr-game/gates/journey-board-001/unreal.log"
```

The launch is an interactive test window requiring actual focus, not a background helper. Do not add `-NullRHI` or use a hidden-window launcher to make it pass. Source and module hashes, the fixture/input asset bytes, launch time, process ID, native exit and fresh exact-identity report must be bound by the execution owner before treating any result as current evidence. The command above is an invocation recipe, not an executed receipt.

The explicit `?game=` is required while the inherited `DefaultEngine.ini` still supplies `LocalMapOptions=?game=/Script/SeaplaneVR.SeaplaneFlightGameMode`. A map's saved mode alone does not prove that the client URL selected the production Journey mode. The test checks the actual mode and will fail a legacy launch.

The test sends explicitly simulated keyboard events through `APlayerController::InputKey(FInputKeyEventArgs::CreateSimulated(...))`. The ordinary Enhanced Input mappings and runtime guards process them. It never calls `RequestBoard`, `ConfirmSittingOrResume`, an action handler or a router setter. This proves the mapped software path, not physical keyboard delivery or Sense hardware.

The current input configuration does not enable platform-user input filtering. If that policy changes, the default simulated device ID may be rejected by PlayerController before mapping; the event's handled flag and unchanged state remain failure evidence. Do not disable a global filter to pass this test; bind a legitimate local-player device in a bounded correction if actual execution establishes that cause.

The bounded sequence is: press/hold F to resume; confirm the held key does not also board; release and press F to board; retain that press through fade and prove calibration still needs a new press; release/stabilize/press F to confirm sitting; verify the same rig reaches the reviewed completed eye position/rotation, cockpit contexts and neutral physics reset; press/release S while engine-off and physically moored to observe positive pitch then neutral through the sole router. It requires fresh, monotonic completed physics publications and preserves the body generation. It finishes seated without releasing the berth. Overall watchdog: 45 seconds.

Detailed state/input/message/physics events are saved to `Saved/Automation/JourneyClientBoarding/<run-id>/result.json`. Missing/incorrect assets, mode, start, focus or guards produce failure rather than fixture repair. A failure may leave the authored client scene in its last actual state; only F/S keys injected by this test are released during cleanup. Normal process teardown remains the owner's responsibility.

Separate work remains: rendered prompt/fade inspection, shore navigation, actual gangway and bow-socket mooring checks, M/I separation, departure, safe exit fallback, focus-loss recovery, full journey/flight integration and PSVR2 controls. This candidate adds no product acceptance claim. Its `ClientContext` keeps it outside editor-context policy/math runs; once other editor tests such as `Journey.PresentationMath` are integrated, their wrapper inventory must be updated explicitly rather than assuming the earlier eleven-row count.

## Fixed MCP authoring recipe (source preparation only)

`scripts/game/make_journey_client_fixture.py` is a new fixed entrypoint for root to register and execute through Unreal MCP. It has not run in Unreal. A's measured aircraft traversal/anchor profile and its Unreal import receipt are still pending. The recipe refuses missing prerequisites before creating data, actors or a map; it does not fabricate a collider, socket, source clearance result or near-berth coordinate.

Set `SEAPLANE_JOURNEY_FIXTURE_MODE=APPLY`, `SEAPLANE_JOURNEY_FIXTURE_PROFILE` to the reviewed integration JSON, and `SEAPLANE_JOURNEY_FIXTURE_EVIDENCE` to a new receipt path. Default mode is `AUDIT`. `APPLY` creates the absent dedicated map and a fixture-only data asset with the exact compiled aircraft defaults; an existing map is audited without saving. Partial work is retained and refused on retry. Saved-scene reload is included, but a separate fresh editor/client remains required. No production map, input asset, visual Blueprint or imported aircraft package is authored here.

The required Blueprint is `/Game/SeaplaneVR/Fixtures/Journey/BP_S21_JourneyFixture`, a separately compiled copy/child of the production Journey visual assembly. Its 28 parts keep the recovered source names, pivots and parents; only its Hull reference uses `/Game/SeaplaneVR/Aircraft/Journey/SM_S21_JourneyHull`. That socket derivative is authored by the separate `make_journey_mooring_socket.py` recipe and must have a successful saved, fresh-editor `AUDIT` receipt. The original `/Game/SeaplaneVR/Aircraft/Journey/BP_S21_Journey` and 32 imported L1 packages remain protected. The fixture recipe checks the actual template socket and composes its local transform with the Hull's direct physics-root-relative transform before any map mutation.

The integration profile has schema `seaplane-journey-client-fixture-v1` and these fields:

| Field | Exact contract |
|---|---|
| `map`, `blueprint`, `units`, `sea_level_cm` | Fixed paths above; `centimetres`; zero/default flat water. |
| `frozen_files` | Absolute filename → SHA256 for actual source/receipts, including this recipe, input recipe/profile, compiled runtime DLL, aircraft data header, pure flight kernel and water subsystem source. |
| `frozen_assets` | `/Game` package → SHA256 for both Blueprint packages, all 28 referenced meshes, all 27 input assets, traversal and support assets. |
| `aircraft_world`, `player_start_world` | Measured rigid poses; `location_cm` XYZ and `rotation_deg` pitch/yaw/roll, three finite values each. No scale override. |
| `anchors` | Exactly `seat_base_in_physics`, `seat_eye_in_physics`, `approach_in_physics`, `exit_left_in_physics`, `exit_right_in_physics`, `stick_grip_in_physics`, `throttle_grip_in_physics`, each a measured rigid pose. |
| `traversal` | Imported asset, `relative_pose`, and `collision_readback` containing the existing import helper's `facts` plus each convex's `export_text()` under `convex_serialized`. One mesh with separate simple convex solids around the opening; no complex-as-simple. |
| `supports` | Nonempty list of unique alphanumeric `name`, imported `asset`, `world_pose`, and actual `collision_readback`. These provide the actual supported start and exit floors. |
| `mooring` | `component_tag=seaplane-part:Hull`, `socket_name=MooringSocket`, measured `in_physics` pose, and hash-bound `reload_receipt` from the separate socket recipe. |
| `clearance_receipt` | Hash-bound integration receipt with schema `journey-local-clearance-v1`, `result=PASS`, exact same `anchors`/`traversal`, and measured true checks `open_cockpit`, `seat_eye`, `left_exit`, `right_exit`, `controls_reach`. This is a proposed G integration receipt; A's actual source schema need not change to match it. |

The integration receipt must preserve the actual A source/import provenance and measurements; a handwritten PASS is not clearance evidence. The authored source check covers a standing capsule radius 30/half-height 88 cm, head radius 10 cm, hand radius 4 cm and seat-eye adjustment envelope ±15/±10/±15 cm. Exit anchors describe floor points, while `ApproachReachCm` measures from the capsule center. The client still performs its own actual spawn/floor/head tests. No source report substitutes for those runtime queries.

The new fixture keeps `reviewed_gangway_stowed` and `reviewed_gangway_clearance_volume` false, so it cannot release the berth. It proves only the bounded mapped boarding/calibration sequence after a real client test passes. The eventual shore route, safe exits, gangway occupancy/STOW interlock and departure remain separate work.
