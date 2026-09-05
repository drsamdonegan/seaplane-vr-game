# ClientBoarding cycle 3: resumed, then failed a composite guard

The three-run campaign remains **PARKED (3/3)**. No fourth run, engine call, runtime change or gate relaxation was performed for this diagnosis. The candidate change only improves the existing client test's observations and failure messages.

## Runtime evidence

Root's immutable archive is `docs/audits/2026-09-05-journey-client-fixture/build10-client3`. Its manifest SHA256 is `6777718d9c08015eb182d9f01b8de08e07e57ff858988255f19c30789444f4f7`. This review verified all seven archived payload byte counts and hashes. `evidence.json` binds that archive, the current runtime/test source and the installed engine source used below. It does not replace or rewrite the original evidence.

Build 10 completed successfully. Client PID 17272 exited 255 with drained output and unchanged inputs. Initial raw F was unknown; the corrected driver sent a public release, then observed released mapping state and 0.7501119 s wall / 0.7500791 s world stability over 360 later frames before a new press. The engine then logged `state=0 detail=Resumed` followed by `state=1 detail=Press F to board`. At cleanup, F remained down with raw value `(1,0,0)`, the character remained Approaching, and completed aircraft physics had advanced 1.0015114 s since the press. The release/stability driver correction succeeded.

The old message “mapped F did not resume into supported near-approach state” combines four conditions:

| Required condition | Cycle 3 evidence |
|---|---|
| Journey state is Approaching | Recorded state 1 and matching runtime prompt after resume. |
| Exact on-foot mapping contexts and priorities | Not recorded at failure. |
| `CharacterMovement::IsMovingOnGround()` | Not recorded at failure. |
| `PlayerController::IsInputKeyDown(F)` | Raw `KeyState.bDown=true` was recorded during synchronous cleanup. Installed `PlayerController.cpp:6095` delegates to `PlayerInput::IsPressed`, whose digital-key path returns that same `bDown` (`UserInterface/PlayerInput.cpp:2227`). This strongly supports the held-key predicate. |

The test did not record individual predicate booleans before cleanup. Therefore the failed predicate cannot be relabeled as a measured ground/context result. Boarding and seated controls were not reached.

## Concrete startup movement defect in the source path

There is a specific initialization hazard, distinct from the successful F action:

1. `SeaplaneJourneyGameMode::RestartPlayer` creates the native default pawn through `RestartPlayerAtPlayerStart` only after the world begins play. Installed `GameModeBase.cpp:1225,1295,1362` spawns first and possesses afterward. `Actor.cpp:4508–4529` dispatches BeginPlay during ordinary nondeferred spawning into a begun world.
2. `ACharacter::PostInitializeComponents` only initializes an unpossessed standalone character's movement mode when `bRunPhysicsWithNoController` is enabled (`Character.cpp:164–168`). The Explorer does not enable it. `CharacterMovementComponent.h:496–502` explicitly documents that flag's initialization behavior. MovementMode is zero-initialized `MOVE_None`; the movement constructor sets DefaultLandMovementMode to Walking but does not set MovementMode.
3. Explorer `BeginPlay` sets OnFoot and immediately calls `Suspend` (`VRExplorerCharacter.cpp:116–120`). `Suspend` calls `SaveFootState`, which copies the current MovementMode and custom mode verbatim (`:364–370,739–748`), overwriting the header's initial saved Walking value. It then disables movement and its tick.
4. Later possession/restart can call `ACharacter::Restart` and `SetDefaultMovementMode` (`Character.cpp:1375–1388`; `Pawn.cpp:496–515`). This does not update the Explorer's saved movement snapshot. Repeated Suspend while already suspended exits immediately, so input setup does not repair that saved value.
5. Explicit F resume calls `RestoreFootMovement`, restoring the saved mode verbatim and reenabling the saved tick (`VRExplorerCharacter.cpp:438–465,591–598`). Restoring a saved `MOVE_None` leaves locomotion disabled even though the journey state changes to OnFoot/Approaching. `CharacterMovementComponent.cpp:3843` returns grounded only for Walking/NavWalking with an UpdatedComponent. The None-mode transition also clears floor/base state and stops movement (`:1451–1487`).

This source path predicts a grounded-predicate failure and unusable locomotion after a successful resume. The unchanged recorded head at Z292 cm is consistent with that prediction, but is not a substitute for the missing mode/context measurement. The current `ApplyContexts` path independently requests Global priority 100 plus OnFoot priority 10 on resume; changing the approach prompt does not rebuild an unchanged desired context list. No deterministic context-removal defect was found in this bounded review.

## Focused candidate for a future pass

The committed test-only delta records all four exact booleans immediately before cleanup and retains their same truth requirements and 1.0 s hold. It additionally records public MovementMode/custom mode, movement tick/active state, grounded status, CurrentFloor blocking/walkable/penetration/distance/component, and all six actual context memberships/priorities. Failure messages now identify state, contexts, grounded movement or held key separately. Initial release, raw input routing, stability limits, 45 s watchdog, all subsequent boarding/calibration/control assertions and campaign caps are unchanged. No runtime internals are read or edited.

A narrowly scoped runtime fix can initialize the movement mode **once**, before the initial unpossessed `MOVE_None` snapshot in BeginPlay, using `SetDefaultMovementMode`. That is the same engine floor/base initialization used by Character restart; it can produce Falling when unsupported. Immediately afterward the existing initial Suspend still stops movement and requires the same explicit stable released-key resume. Preserve all later legitimate saved modes. Do not globally coerce every saved None to Walking, force `bRunPhysicsWithNoController`, set test state directly, skip the grounded guard, or substitute the approach prompt for support evidence.

That production correction is a proposal, not part of this commit. For a later deliberately reopened execution pass, first verify startup default-mode capture through the normal production spawn path, exact suspension and resume semantics, actual walkable support, and later focus restore while preserving a legitimate nondefault movement mode. A component-only test that manually sets Walking before BeginPlay would miss this defect. Actual client execution is still required; this source review grants no new runtime or headset acceptance.

Validation here: all seven archived raw payloads verified, installed public APIs/source paths reviewed, and the focused source diff passed whitespace/error checks. No Unreal build or automation was run.
