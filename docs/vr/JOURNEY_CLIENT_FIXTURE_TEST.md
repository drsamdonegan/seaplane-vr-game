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
  /Game/SeaplaneVR/Maps/L_JourneyClientFixture ^
  -game -flat -NoHMD -windowed -ResX=1280 -ResY=720 -nosound -nop4 ^
  -SeaplaneJourneyFixtureMap=/Game/SeaplaneVR/Maps/L_JourneyClientFixture ^
  -SeaplaneJourneyRunId=journey-board-001 ^
  -ExecCmds="Automation RunTests SeaplaneVR.Journey.ClientBoarding;Quit" ^
  -TestExit="Automation Test Queue Empty" ^
  -ReportExportPath="C:/Users/User/Desktop/seaplane-vr-game/gates/journey-board-001/report" ^
  -abslog="C:/Users/User/Desktop/seaplane-vr-game/gates/journey-board-001/unreal.log"
```

The launch is an interactive test window requiring actual focus, not a background helper. Do not add `-NullRHI` or use a hidden-window launcher to make it pass. Source and module hashes, the fixture/input asset bytes, launch time, process ID, native exit and fresh exact-identity report must be bound by the execution owner before treating any result as current evidence. The command above is an invocation recipe, not an executed receipt.

The test sends explicitly simulated keyboard events through `APlayerController::InputKey(FInputKeyEventArgs::CreateSimulated(...))`. The ordinary Enhanced Input mappings and runtime guards process them. It never calls `RequestBoard`, `ConfirmSittingOrResume`, an action handler or a router setter. This proves the mapped software path, not physical keyboard delivery or Sense hardware.

The current input configuration does not enable platform-user input filtering. If that policy changes, the default simulated device ID may be rejected by PlayerController before mapping; the event's handled flag and unchanged state remain failure evidence. Do not disable a global filter to pass this test; bind a legitimate local-player device in a bounded correction if actual execution establishes that cause.

The bounded sequence is: press/hold F to resume; confirm the held key does not also board; release and press F to board; retain that press through fade and prove calibration still needs a new press; release/stabilize/press F to confirm sitting; verify the same rig reaches the reviewed completed eye position/rotation, cockpit contexts and neutral physics reset; press/release S while engine-off and physically moored to observe positive pitch then neutral through the sole router. It requires fresh, monotonic completed physics publications and preserves the body generation. It finishes seated without releasing the berth. Overall watchdog: 45 seconds.

Detailed state/input/message/physics events are saved to `Saved/Automation/JourneyClientBoarding/<run-id>/result.json`. Missing/incorrect assets, mode, start, focus or guards produce failure rather than fixture repair. A failure may leave the authored client scene in its last actual state; only F/S keys injected by this test are released during cleanup. Normal process teardown remains the owner's responsibility.

Separate work remains: rendered prompt/fade inspection, shore navigation, actual gangway and bow-socket mooring checks, M/I separation, departure, safe exit fallback, focus-loss recovery, full journey/flight integration and PSVR2 controls. This candidate adds no product acceptance claim. Its `ClientContext` keeps it outside editor-context policy/math runs; once other editor tests such as `Journey.PresentationMath` are integrated, their wrapper inventory must be updated explicitly rather than assuming the earlier eleven-row count.
