# Chaos execution-path source audit — 2026-09-05

## Result and scope

The installed UE 5.8.2 source contradicts the runtime spec's assertion that
`FBodyInstance::AddCustomPhysics` invokes the delegate once per Chaos integration
substep. This implementation invokes it immediately with the scene's physics-frame
delta. The existing lifetime smoke test proves callbacks occur and body recreation
can complete; it does not prove the required execution frequency or delta.

This is a source audit and preparation for a focused P1.H spike. No engine process,
MCP operation, build, test, or gameplay change was run for this audit. The candidate
replacement below has not been compiled or measured. This report does not supersede
the authoritative plan or silently select a new runtime API.

The production outcome remains an Unreal-only playable PSVR2 game. Blender can
author assets. The old Unity runtime references in this worktree's orientation
documents are historical and do not change the user's 2026-09-05 scope correction.

## Evidence identity

Installed engine root: `C:/Program Files/Epic Games/UE_5.8/Engine`.
Paths prefixed `Source/` below are relative to that root.

`Build/Build.version` records:

| Field | Value |
|---|---|
| Major/minor/patch | 5.8.2 |
| Changelist | 56702186 |
| CompatibleChangelist | 55116800 |
| BranchName | ++UE5+Release-5.8 |
| IsLicenseeVersion | 0 |
| IsPromotedBuild | 1 |

The source files read have these SHA256 hashes:

| Path below `Source/Runtime/` | SHA256 |
|---|---|
| `Engine/Private/PhysicsEngine/BodyInstance.cpp` | `576add474807e3b9fbe63a735c217f82d4b57de9947f25673bb4b3deb8b2c07a` |
| `Engine/Private/PhysicsEngine/Experimental/PhysScene_Chaos.cpp` | `6a211f348e562f6732d24fec81bb135eb755d6f4fe026ab98af389367bb6a934` |
| `PhysicsCore/Private/ChaosScene.cpp` | `cec5aac3224fcb044678b4164d82cf41bb485b310726d6894276a414411b3fba` |
| `Experimental/Chaos/Public/Chaos/SimCallbackObject.h` | `7ebdd76b2924d26e70c3fc5fb2fbc5b8c814aab61ccb6d779f9739c886d60092` |
| `Experimental/Chaos/Private/Chaos/Framework/PhysicsSolverBase.cpp` | `59bc53edf1598c3d3b9b79b2c39a44248645c39ed81fe41fd7c06dedfa026fbb` |
| `Experimental/Chaos/Private/PBDRigidsSolver.cpp` | `93efe25e4ea663735ebe3ad2ad737945f768b89b1fe9529e722a7adff651fdc4` |

The isolated report worktree was at `059d7ffa50e44cdbf3dbe6b671eaa67e1ea313ad`
when this report was created. The runtime observations were read from the shared
main checkout; no source edits were made in either checkout by this audit.

## Demonstrated source facts

### 1. AddCustomPhysics executes immediately

`Source/Runtime/Engine/Private/PhysicsEngine/BodyInstance.cpp:3726–3738` calls
`FPhysicsCommand::ExecuteWrite(GetPhysicsActor(), ...)`. Inside that synchronous
call, a non-kinematic body's scene receives `AddCustomPhysics_AssumesLocked`.

`Source/Runtime/Engine/Private/PhysicsEngine/Experimental/PhysScene_Chaos.cpp:1665–1668`
contains this implementation:

```cpp
void FPhysScene_Chaos::AddCustomPhysics_AssumesLocked(
    FBodyInstance* BodyInstance, FCalculateCustomPhysics& CalculateCustomPhysics)
{
    CalculateCustomPhysics.ExecuteIfBound(MDeltaTime, BodyInstance);
}
```

There is no custom-physics delegate queue in this function.
`PhysInterface_Chaos.cpp:589–610` establishes the write lock and immediately calls
the supplied function. Therefore, for the current component's PrePhysics call
site, the custom delegate executes within that game-thread registration call.
This is a source conclusion, not a newly captured runtime trace.

### 2. The scene delta and solver substep delta are distinct

`Source/Runtime/PhysicsCore/Private/ChaosScene.cpp:331–353` sets the scene
`MDeltaTime` to the incoming interval clamped by
`InMaxSubsteps * InMaxSubstepDeltaTime` when substepping is enabled. It separately
sets the solver's maximum delta and maximum number of substeps.

`Source/Runtime/Experimental/Chaos/Private/Chaos/Framework/PhysicsSolverBase.cpp:581–645`
splits the accepted interval into solver steps. For variable substepping it uses
`ceil(DtWithPause / MMaxDeltaTime)`, limits the count, and computes the internal
step delta. The installed source explicitly describes time loss when the interval
cannot fit within the configured maximum steps and delta.

Thus a callback count incremented by every `AddCustomPhysics` call is a
registration/frame count, not evidence of individual force reevaluation before
each integration step.

### 3. The existing lifetime probe is insufficient for the claimed contract

Project files below are relative to `unreal/SeaplaneVR/Source/`.

`SeaplaneVRTests/Private/Physics/SeaplaneChaosRegressionProbe.cpp` binds a raw
non-UObject bridge and requires at least three callbacks before and after body
recreation. Its `FenceBridge` at lines 267–283 first deactivates the bridge,
performs an empty `ExecuteWrite` on the body handle, and checks the in-flight
counter. It does not measure registration-to-callback multiplicity or a scene
completion barrier. A passing historical result cannot establish those missing
properties.

### 4. Current production flight code has additional contract gaps

| Project source location | Observed behavior |
|---|---|
| `SeaplaneVR/Private/Flight/SeaplaneFlightModelComponent.cpp:24` | Delegate uses `BindUObject` on the component. |
| Same file, lines 97 and 174 | Callback dereferences the aircraft Data Asset and invokes Hydrodynamics/Water objects. |
| Same file, lines 54–76 | Water receives world time and telemetry is assembled in PrePhysics from the previous step. |
| Same file, lines 84–87 | EndPlay only sets an atomic active flag. |
| `SeaplaneVR/Private/Water/SeaplaneHydrodynamicsComponent.cpp:22–34` | Callback path looks up/casts a provider and iterates the Data Asset's mutable `TArray`. |
| `SeaplaneVR/Private/Flight/SeaplaneScriptedPilot.cpp:75` | Pilot advances by game/world tick delta. |
| `SeaplaneVRTests/Private/Flight/FlightSmokeTest.cpp:76,104–105` | Flight acceptance deadlines and CSV sampling advance by wall time. |

The aircraft currently establishes no explicit tick prerequisite between its
scripted pilot and flight snapshot construction. Both use `TG_PrePhysics`.

The smoke test also first marks the climb target reached before testing its
deadline. A first qualifying sample after 60 seconds can therefore suppress the
"missed climb" failure. Deadline acceptance must use the qualifying sample's
simulation time explicitly.

## Available engine interfaces and limits of the evidence

The installed headers expose:

```cpp
FPhysicsCommand::ExecuteWrite(FPhysScene*, TFunctionRef<void()>);
FPhysicsCommand::ExecuteWrite(const FPhysicsActorHandle&,
    TFunctionRef<void(const FPhysicsActorHandle&)>);
FChaosScene::WaitPhysScenes();
FChaosScene::GetCompletionEvents();
```

`Source/Runtime/Engine/Public/Physics/Experimental/PhysInterface_Chaos.h:80–87`
contains the write overloads. `PhysicsCore/Public/Chaos/ChaosScene.h:122,152`
declares the completion methods.

`PhysicsCore/Private/ChaosScene.cpp:579–597` waits outstanding completion events;
it additionally drains pending solver tasks for asynchronous-results solvers.
Do not wait while retaining a scene write lock that completion work may need.

`Engine/Private/PhysicsEngine/PhysLevel.cpp:257–289` makes `TG_EndPhysics` wait
for completion and `FinishPhysicsSim` before allowing the following tick group
to complete. `PhysicsCore/Private/ChaosScene.cpp:500–577` synchronizes body results
before broadcasting `OnPhysScenePostTick`. This supports a final-body read in
`TG_PostPhysics`; it does not itself prove a new callback's retirement protocol.

### Untested candidate: a solver-owned integration callback

`Chaos::TSimCallbackObject` with `Chaos::ESimCallbackOptions::PreIntegrate` and
`OnPreIntegrate_Internal()` is the most direct candidate for a bounded spike.
`SimCallbackObject.h:327–334` describes that hook as once per simulation substep,
before integration. `PBDRigidsSolver.cpp:769–777` dispatches it from the evolution's
pre-integration callback. The evolution calls that callback immediately before
`Integrate(Dt)` in
`Source/Runtime/Experimental/Chaos/Private/Chaos/PBDRigidsEvolutionGBF.cpp:572–581`.

This should retain synchronous solver settings. It does not require enabling
`bTickPhysicsAsync` or the `RunOnFrozenGameThread` callback option.

Do not substitute `OnPreSimulate_Internal` solely on its name. Its header comment
at `SimCallbackObject.h:319–324` distinguishes a simulation step from an evolution
substep. UE 5.8 also splits configured substeps into solver steps in
`PhysicsSolverBase.cpp`, so observed frequencies may coincide in this configuration.
Measure callback frequency against integration steps and explicitly prove
`GetDeltaTime_Internal()` matches the interval integrated. The delta is assigned
at solver-step scope; `OnEvolutionPreIntegrate(Dt)` does not itself pass `Dt`
as a callback argument.

Registration and retirement APIs are
`CreateAndRegisterSimCallbackObject_External<T>()` and
`UnregisterAndFreeSimCallbackObject_External(ISimCallbackObject*)` in
`Chaos/Framework/PhysicsSolverBase.h:411–465`. The solver owns callback retirement.
Do not manually delete a callback after requesting unregister. The exact ordering
between deactivation, queued retirement, body recreation and scene completion
must be proved by the spike; an empty write lock is not that proof.

The stock templated output helper can allocate when its pool is empty
(`SimCallbackObject.h:685–695`). A no-allocation solver contract requires bounded
project-owned output storage or a demonstrated allocation-free provisioning
strategy. Merely choosing `TSimCallbackObject` is not sufficient.

## Safe focused spike sequence

1. Coordinate the live working-tree/engine owner. Add a development-only execution
   probe before changing flight coefficients. Record engine build/source identity,
   configured substepping/async values, GT registration sequence, callback thread,
   callback sequence/delta, solver step, integrated time and body generation.
2. Measure the current `AddCustomPhysics` path at 60, 90 and 120 Hz plus an injected
   hitch. Require trace evidence for its actual multiplicity and delta. Preserve
   this diagnostic even if the replacement succeeds.
3. Spike the solver-owned PreIntegrate adapter on an isolated test body. Read the
   physics-thread body representation through the selected Chaos handle/proxy API;
   do not call component/body-instance getters from an internal solver callback
   merely because they were used by the immediate game-thread path. Compare a known
   force/impulse with the integrated velocity. Confirm actual count and elapsed
   time, cap behavior, no frozen-GT option, and no callback allocations.
4. Prove retirement: stop publication/registration, deactivate through the
   selected synchronization path, request solver-owned unregister, reach the
   documented completion/retirement boundary outside any scene write lock, verify
   no calls in flight or after retirement, then recreate/destroy the body. Exercise
   destroy immediately after publication, repeated recreation, map unload and reset.
5. Record the observed API decision in the engineering spec and plan decisions.
   Do not claim compliance or proceed with flight tuning until execution and
   lifetime evidence pass. The old AddCustomPhysics assertion needs correction
   even if the candidate spike fails.

## Bounded follow-on implementation

Preserve current flight coefficients while extracting:

- `FSeaplaneTuningSnapshot`: validated scalar coefficients and fixed-capacity probes.
- `FWaterWaveSnapshot`: flat-water first; pure SI evaluator taking simulation time.
- `FSeaplaneRigidState`: pose, COM and linear/angular velocities in SI.
- `FSeaplanePhysicsInputSnapshot`: continuous controls, values, sample sequence/epoch.
- `FSeaplaneSolverState`: persistent engine/trim/filter state and simulation time.
- `FSeaplaneSubstepOutput`: force/moment, regimes, delta/count and failure flags.

Data Assets/providers remain game-thread owners and copy values into the bridge.
Reject capacity overflow; never truncate or iterate dynamic authoring containers
inside the solver. Keep any non-UObject physics handle/proxy in a narrow adapter
outside the pure solver input/state, with a generation/lifetime contract.

Publish inputs in PrePhysics, then read completed body pose/velocities and latest
complete output in PostPhysics. Add explicit pilot/input-to-snapshot and
presentation-to-seat-follow tick prerequisites. Use a bounded edge queue with
sequence/epoch acknowledgement; reset/focus loss must not concurrently rewind the
consumer's indices. Callback output may describe pre-integration force state but
must not masquerade as the completed body pose.

Publish accepted solver simulation time in presentation telemetry. Start pilot
and tests from one simulation origin. Select keys, sample CSV and evaluate the
60/170-second deadlines using that clock. Keep a separate wall-clock watchdog
only for hung infrastructure. For repeatable input at different render rates,
pre-bake bounded pilot keys/events and select them at integration boundaries.

Focused verification after the execution spike:

1. Pure flat-water and aero equivalence, finite-state and snapshot validation.
2. Buffer/edge sequence, epoch invalidation, wraparound/overflow and exactly-once
   consumption, including four-step frames and focus loss.
3. Callback retirement/body-recreation/map-unload stress and allocation checks.
4. One impulse proving PostPhysics presentation receives the just-integrated pose.
5. Pause, time dilation, hitch and deliberately late-climb deadline tests.
6. Separate client-context reports for `SeaplaneVR.Smoke.ChaosLifetime`,
   `SeaplaneVR.Input.Pass0Replay` and `SeaplaneVR.Flight.Smoke`. Preserve existing
   flight acceptance thresholds. Only then begin measured aero/planing tuning.

No new pass result is asserted by this report.
