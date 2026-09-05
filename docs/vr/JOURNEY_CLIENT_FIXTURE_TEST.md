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

## Fixed MCP authoring recipe (actual source, engine execution pending)

The fixed `scripts/game/make_journey_client_fixture.py` entrypoint now derives all seven anchors, the berth/start, visual frame and support placement from the pinned A boarding profile. It no longer accepts handwritten coordinates or a proposed clearance PASS receipt. A's nominal head/hands/exits source checks are retained with the known full-upper-adjustment and standing-cockpit failures. Native asset audits and the actual client collision tests remain necessary.

The compiled runtime must include `5d68d17`'s read-only `WaterSurfaceSubsystem.GetActiveProviderObject` before fixture authoring. Python cannot read the protected `ProviderObject` property directly. The recipe checks the active provider in both the current and newly loaded fixture worlds; the client test checks its own active flat provider at zero centimetres before input and throughout the probe. The getter changes no provider, clock or physics behavior. Its new UHT declaration and client assertions still require root's next build; traversal and visual recipes do not depend on it.

Run root's fixed MCP recipes in this order, saving and auditing each in a fresh editor before consuming its receipt:

1. `import_journey_traversal.py`: one owner and all26 exact UCX pieces. See `JOURNEY_TRAVERSAL_IMPORT.md` for staging and environment keys.
2. `make_journey_mooring_socket.py`: separate source-derived Hull socket; preserve32 imported L1 packages.
3. `make_journey_fixture_visual.py`: copy the original visual BP to `/Game/SeaplaneVR/Fixtures/Journey/BP_S21_JourneyFixture`, subtract the Hull source origin from root-attached components, preserve nested PropDisc offset, and apply only the authorized left-throttle−90cm UnrealY change. Env `SEAPLANE_JOURNEY_FIXTURE_VISUAL_MODE=APPLY|AUDIT`, `SEAPLANE_JOURNEY_FIXTURE_VISUAL_EVIDENCE=<new receipt>`.
4. Native import and host correspondence verification for `/Game/SeaplaneVR/Island/NavRuntime_V1/SM_NAV_Dock_Crossarm` and `COLQ_SM_NAV_Dock_Crossarm`. Both must be the exact source-measured navigation bundle. A failed bounds/correspondence report cannot support the fixture.
5. `make_journey_client_fixture.py` with the receipt-selection JSON below. Env `SEAPLANE_JOURNEY_FIXTURE_MODE=APPLY|AUDIT` (defaultAUDIT), `SEAPLANE_JOURNEY_FIXTURE_PROFILE=<selection JSON>`, and `SEAPLANE_JOURNEY_FIXTURE_EVIDENCE=<new receipt>`.

The selection file contains only paths to real reports; these example filenames are placeholders for completed execution receipts, not created evidence:

```json
{
  "schema": "journey-fixture-bindings-v2",
  "traversal_audit": "gates/mcp/<fresh-traversal-audit>/builder.json",
  "socket_audit": "gates/mcp/<fresh-socket-audit>/builder.json",
  "visual_audit": "gates/mcp/<fresh-fixture-visual-audit>/builder.json",
  "navigation_receipts": [
    {
      "native": "gates/mcp/<crossarm-import>/builder.json",
      "verification": "gates/<crossarm-host-verification>.json"
    }
  ]
}
```

If the two Crossarm assets have separate native batches, list both receipt/verification pairs. The author requires successful modeAUDIT/no-op receipts for traversal/socket/visual and `PASS_SCOPED_IMPORT_CORRESPONDENCE` for the exact navigation assets. It binds receipt/source/binary hashes and current saved asset hashes. A fresh process is an execution-owner requirement; a JSON mode field alone does not prove a process restart.

The derived profile is written in the fixture evidence. The map's provenance tag includes its complete source/asset/receipt identity. Existing maps are audited without saving; mismatched or partial work is retained and refused. `APPLY` creates only the dedicated map and a fixture-only data asset with the exact compiled runtime defaults. It never spawns an editor explorer: the production JourneyGameMode creates the one persistent player/rig in the actual client.

The Hull reference frame is explicit: original sourceZ15.0000009537cm is subtracted once from root-level visual pivots; the imported traversal has identity attachment; the saved seven Hull-relative anchors are used directly. The actual Hull socket remains at `(390,0,4.9999990463)`cm, and the corrected throttle uses UnrealY−45cm. No original L1 mesh or baseline visual BP moves. The original stick pivot remains distinct from the new source-measured grip near its visible top.

The Crossarm render stays visible/NoCollision. Its separate hidden COLQ component uses the configured `IslandTraversalQuery` profile and verified complex surface, including Pawn blocking and Camera ignoring. Aircraft traversal separately uses QueryOnly simple UCX with Pawn/Camera blocking. Neither query mesh is a simulated or welded child. The floor/start placements come from A's measured berth, with the approach anchor a capsule center and exit anchors floor points.

`reviewed_anchors_and_cockpit_clearance` means the exact nominal seated source and matched native traversal have passed these bounded prerequisite checks; it does not claim the full adjustment envelope or standing cockpit is clear. The integrated runtime's pre-calibration collision rejection must be built and exercised. The fixture leaves both gangway stowed/clearance flags false, so the mapped boarding test remains physically moored. Production shore navigation, safe exit execution, occupancy/STOW interlock, departure, physical PSVR2 and visual-quality acceptance remain separate.

This minimal scene contains the aircraft, the measured Crossarm render/query support, one start and simple daylight. Its water provider is functional flat water; it does not author the lagoon's water rendering or production island environment. Review the rendered client as a boarding fixture, then integrate the proven path into the production shore scene.
