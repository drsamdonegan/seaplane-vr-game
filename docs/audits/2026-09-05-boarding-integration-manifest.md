# Boarding source candidate integration manifest

Source candidate, **editor-target build and two focused tests PASS; live journey UNVERIFIED**.
Worktree: `C:/Users/User/Desktop/seaplane-vr-boarding-spike`;
branch: `codex/p1i-boarding-source`; base: `259744d040dcb7f12b0ea7742f9ca8dabb9751ed`.
The original candidate is `4e5d2514bf94f55207b105abdb2da0ebf0dd85bd`; subsequent self-review
fixes stay on that branch. No main-tree source, content, default mode or required test manifest
was changed. This manifest supplements the original 13-file payload below.

| File relative to repository root | Integration role |
|---|---|
| `docs/audits/2026-09-05-boarding-source-spike-checks.json` | Exact candidate/preserved-source hashes and host-only results |
| `docs/audits/2026-09-05-boarding-source-spike.md` | Behavior, collision preconditions and explicit unimplemented contracts |
| `scripts/game/boarding_source_check.py` | Focused structural, scope-preservation and negative controls |
| `unreal/SeaplaneVR/Source/SeaplaneVR/Private/Journey/JourneyInputConfig.cpp` | 20-action / six-context validation and raw release guard |
| `unreal/SeaplaneVR/Source/SeaplaneVR/Private/Journey/SeaplaneJourneyAircraft.cpp` | Independent force actor, one control owner and dock fixture |
| `unreal/SeaplaneVR/Source/SeaplaneVR/Private/Journey/SeaplaneJourneyGameMode.cpp` | Opt-in startup; refuses legacy/duplicate pawn worlds |
| `unreal/SeaplaneVR/Source/SeaplaneVR/Private/Journey/VRExplorerCharacter.cpp` | Persistent rig, movement, boarding, seat follow, exit and context ownership |
| `unreal/SeaplaneVR/Source/SeaplaneVR/Public/Journey/JourneyInputConfig.h` | Canonical semantic/context declarations and input data asset |
| `unreal/SeaplaneVR/Source/SeaplaneVR/Public/Journey/SeaplaneJourneyAircraft.h` | Aircraft setup, socket and control-frame contract |
| `unreal/SeaplaneVR/Source/SeaplaneVR/Public/Journey/SeaplaneJourneyGameMode.h` | Opt-in game-mode API |
| `unreal/SeaplaneVR/Source/SeaplaneVR/Public/Journey/SeaplaneSeatMath.h` | Pure rigid-transform seat / reference-reset calculations |
| `unreal/SeaplaneVR/Source/SeaplaneVR/Public/Journey/VRExplorerCharacter.h` | Explorer state, one HMD/Grip/Aim rig and calibration API |
| `unreal/SeaplaneVR/Source/SeaplaneVRTests/Private/Journey/SeaplaneSeatMathTest.cpp` | Two focused automation identities, both PASS in isolated NullRHI editor context |

## Build and source dependencies

- Reuses existing `SeaplaneFlightModelComponent`, `SeaplaneHydrodynamicsComponent`,
  `FlightInputRouterComponent` and `SeaplaneAircraftDataAsset`. The new minimal
  `SeaplaneVRPlayerController` is declared alongside the journey game mode.
  No flight model is copied. Review any later route-model patch against these component APIs;
  the candidate is based on the commit above, not a claim of compatibility with future changes.
- Current runtime/test Build.cs files already declare the required Engine, InputCore,
  EnhancedInput, HeadMountedDisplay/XRBase and PhysicsCore dependencies. No module dependency
  edit was needed; the isolated UE 5.8.2 editor-target build passed on cycle 2/3. Runtime
  verification remains pending; see [build evidence](2026-09-05-boarding-build/audit.md).
- An isolated editor build must materialize `unreal/SeaplaneVR/BuildScripts/` and the tracked
  `unreal/SeaplaneVR/Plugins/SeaplaneVRGauntlet/` from the same base: the sparse B checkout
  initially omitted them; both were materialized from the unchanged base for the authorized
  isolated build. The project enables that plugin. Use installed UE 5.8 and the
  `SeaplaneVREditor` target. Do not run the inherited capture/build harness with G-bound
  `env.json` paths or share G's active binaries/output while the engine owner is rendering.
- Preserve existing production/diagnostic source and tests. Add
  `SeaplaneVR.Journey.SeatTransformContract` and `SeaplaneVR.Journey.AnalogReleaseContract`
  to main required coverage only after deliberate integration and current main-tree execution.
  They compiled, were discovered and passed in B; its success does not change G's inventory.

## Asset and runtime dependencies

1. Author through Unreal MCP an opt-in journey map, configured explorer BP/input data asset,
   exactly 20 actions / six contexts, visible state/calibration prompts and supported PlayerStart.
   Probe actual PSVR2 Sense bindings; asset names/types alone do not prove usable mappings.
2. Place exactly one independent aircraft using the existing flight data asset and accepted
   visual parts. No simultaneous legacy flight pawn, second rig or duplicated flight ticking.
   Default mode migration must be deliberate after separate journey evidence passes.
3. Author a query-only, non-welded traversal/cockpit collider with a real opening and reviewed
   seat/panel support. The old solid force box ignores Pawn/Camera here and cannot certify
   an open cockpit. Test capsule support/exit sweeps and head/hand occlusion in engine.
4. Read back finite unit-scale physics-relative seat/base/eye/approach/exit/stick/throttle
   transforms in centimetres. Resolve the historical throttle Y sign mismatch from imported
   sockets; do not silently accept Blender Y-left as Unreal Y-right.
5. Validate the fixed-world dock fixture before boarding, explicit seated calibration under
   fade, PostPhysics seat following with one late-updated rig, context held-key transitions,
   reference reset, tracking/focus loss and both blocked exits in engine and on headset.

Production mooring/unmooring, physical RPM safety, bounded SPSC/reset handshake, realistic
cockpit operations, teleport/trim/reset/handedness, takeoff/return and packaging remain gaps
listed in the source audit. The legacy mutable input router is retained for this source slice;
the epoch check does not make it the production threaded transport. No journey or visual gate
is promoted by source review or host checks.
