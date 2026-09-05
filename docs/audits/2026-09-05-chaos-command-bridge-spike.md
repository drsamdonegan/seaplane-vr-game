# Chaos command bridge source spike — 2026-09-05

Later execution evidence: the awake synchronous adapter spike passes; see the
[measured correction checkpoint](2026-09-05-chaos-adapter-awake/README.md). The
[earlier sleeping-body failure](2026-09-05-chaos-adapter-build/README.md) remains an
explicit production integration gap. The live component is not activated.
The design and authored-only status below describe the earlier source checkpoint.

This is an inactive source candidate in the isolated boarding worktree, based on
`8ae862f353cfba0c3a2c59fa7d231cb988ac7e98`. It has not been compiled or executed.
The earlier boarding build/test receipt does not cover these added sources. No
runtime, physics, performance, flight, boarding or PSVR2 gate is promoted here.

The immediate `AddCustomPhysics` implementation remains the sole active flight
force path. The new adapter has no production caller. See the installed-engine
[execution-path audit](2026-09-05-chaos-execution-path.md) for the original defect.

## Owned files and dependencies

Paths below are relative to `unreal/SeaplaneVR/Source/`.

| File | Purpose |
|---|---|
| `SeaplaneVR/Public/Flight/SeaplanePhysicsCommandBridge.h` | Fixed POD queues, command validity, reset protocol, output and lifecycle state. |
| `SeaplaneVR/Public/Flight/SeaplaneChaosAdapter.h` | External facade and non-UObject retirement ticket. |
| `SeaplaneVR/Private/Flight/SeaplaneChaosAdapter.cpp` | Narrow Chaos internal-body adapter and paired integration callbacks. |
| `SeaplaneVRTests/Private/Physics/SeaplaneCommandBridgeTest.cpp` | Five authored protocol test identities. |
| `SeaplaneVR/SeaplaneVR.Build.cs` | Adds the private `Chaos` module dependency. |

The bridge commit excludes R-owned evaluator and plant files. The self-contained
source combination requires the unchanged R plant commit
`ceafb780c0fddacf4401ab2a766c4d0968ff8e4f`, followed by pure kernel/copier commit
`d090ca7fd24b48070ec45cd839b132afc03bbe7e`. That kernel's public header SHA256 is
`25ac29e873b22ff57a127b3bb0c6fb849a2ae66ed4dafc396e723400be417096`.
The kernel uses standard-library values only. Its separate GT copier depends on
the newer `WaterPanels` DataAsset schema; the old probe schema is not substituted.

## Implemented boundary

One external GT producer publishes to a 16-slot SPSC input queue. One solver
consumer publishes whole results to a 64-slot output queue. All storage is allocated
before registration. Neither side rewinds the other side's index or copies data
concurrently under a seqlock. Overflow is an explicit fault; unread data is not
replaced. Queue capacity is a source-spike limit, not an accepted shipping setting.

Each command carries body generation, epoch, monotonically increasing sequence,
solver-clock sample time and finite expiration. Nonfinite/out-of-range controls,
future timestamps, wrong bodies, invalid epochs and stale held input fail closed.
A newer reset carries neutral controls and cannot arm input. A neutral resume must
follow its completed acknowledgement in GT PostPhysics and a strictly later
external frame. The consumer independently requires the reset/resume order. Old
epoch packets are discarded without rewinding queue indices. Fault recovery needs
a newer reset epoch.

The solver-owned callback requests `PreIntegrate`, `PostIntegrate` and particle
unregister notifications. It uses the internal rigid-body handle, copies origin,
COM, rotation, linear/angular velocity into SI values and invokes the pure kernel
with the consumed solver clock and delta. The callback never looks up a UObject,
world, provider, router or DataAsset. Tuning and flat-water values are frozen when
registered. No async-results or frozen-GT mode is enabled.

Force and torque cross one conversion boundary: N to UE force by 100, N·m to UE
torque by 10,000. The adapter records its own added acceleration and removes only
that contribution after integration; it does not overwrite integrated velocity,
gravity or another contributor's acceleration. This pairing is source-reasoned,
not measured. A missing callback pair, oversize/nonfinite delta or repeated/
nonconsecutive solver timestamp faults instead of claiming valid substeps.

An invalid/reset control frame still permits a neutral passive aero/hydro
evaluation. It does not remove buoyancy or move the body. Invalid body/time/kernel
state prevents force application. Diagnostics distinguish neutral controls,
evaluation/application, callback completion and faults.

Output contains the consumed command identity, callback count, actual callback
thread/context flags, solver time/delta, force evaluation and pre-integration rigid
state. It is **not** the completed contact-solved presentation pose. GT readback
requires the scene completion barrier; an output sequence behind the started
callback count cannot masquerade as the current step.

## Retirement usable from component teardown

`BeginRetirement_External` must run on the game thread while the synchronous scene
and body are valid, outside scene locks and GC. It stops publication first, waits
existing scene tasks, and verifies no callback or paired force cleanup remains
in flight. It then clears the callback's internal body pointer and queues
`UnregisterAndFreeSimCallbackObject_External`.

Success means the body is detached and may finish component/body destruction.
It does **not** mean Chaos has deleted the callback. No future frame is waited for
inside EndPlay. A non-UObject `FSeaplaneRetirementTicket` retains shared bridge
storage without a body/scene/UObject/raw callback pointer. The solver callback
also owns that storage, so dropping a pending ticket when the component dies does
not free the callback's data early. Stopped callbacks cannot dereference the body.

Final retirement requires the solver-owned callback destructor acknowledgement
and zero in-flight callbacks. A ticket can be kept by a test or runtime owner to
observe this separately. The same adapter refuses re-registration before final
retirement and requires a strictly newer body generation. `StopAndFence_External`
is a convenience final-status check; a false result after successful detachment
does not instruct EndPlay to wait for another frame.

Installed `PhysicsSolverBase.h:453–465` queues removal through the marshalling
manager. `ChaosMarshallingManager.h:429–434` adds removal to producer data;
its `.cpp:151–170,247–273` frees callbacks when the corresponding data is retired.
`WaitPhysScenes` waits existing tasks; it does not flush that producer queue.
Normal solver teardown in `PhysicsSolverBase.cpp:378–420` waits/checks outstanding
work through the engine's world-destruction protocol, changes its own shutdown
mode and dispatches a zero-delta flush before deleting the solver. This project
does not manually imitate that shutdown sequence. Map-teardown proof remains an
engine-spike requirement.

If detachment fails, the caller must retain the live scene/body and report the
failure. The implementation does not silently delete a callback, reuse its raw
pointer or declare a stop flag equivalent to retirement.

## Exact activation preconditions and next integration

1. Compile the combined B + R sources and run the five protocol identities below.
   Then create an isolated test body and adapter; do not enable the live component.
2. Measure PreIntegrate/PostIntegrate multiplicity, actual integrated delta and
   constant-wrench impulse at 60/90/120 Hz and a hitch. Prove the force removal
   pairing, time cap behavior, no callback allocations and latest-output identity.
3. Exercise stop immediately after registration/publication, active stop, repeated
   body recreation and map unload. Prove safe body detachment, destructor ack,
   zero in-flight callbacks, no callback body access after detachment and no
   retained storage after final solver destruction. Do not infer this from flags.
4. Only after that measured API decision, make `SeaplaneFlightModelComponent` own
   one adapter and pre/post-physics ticks. Require one dynamic body, identity
   body/solver association and synchronous solver settings. Validate/freeze tuning
   and water on the GT; derive commands from the published solver clock.
5. Switch force ownership atomically: remove the live `AddCustomPhysics` submission
   when the adapter becomes active. Do not run both force paths. Retain the legacy
   probe only as an explicit diagnostic path. Add input/pilot → PrePhysics and
   PostPhysics presentation → seat-follow tick prerequisites.
6. Read the just-completed body pose/velocity in PostPhysics and publish it beside
   coherent solver telemetry; use this simulation clock for pilot/CSV/deadlines.
   On focus loss/reset, complete the neutral epoch handshake before resuming.

The bounded spike does not implement live component activation, physical reset/
teleport operations, a general engine/mooring edge queue, multiple producers,
dynamic tuning, generated waves or the final presentation/seat-follow tick.
`bEngine` is an absolute desired value in a continuous command, not an exactly-once
toggle event. The frozen kernel currently supports only explicit disabled/flat
water and rejects other kinds. Those omissions are integration work, not passes.

## Authored verification, not executed

All five use EditorContext/ClientContext and ProductFilter:

- `SeaplaneVR.Physics.CommandBridge.Queue`: FIFO, wraparound, full/empty rejection,
  overflow preserves unread records, no duplicate consumption.
- `SeaplaneVR.Physics.CommandBridge.Epoch`: neutral reset, missing resume, recovery,
  held values across four consumer steps, old-epoch discard, sequence regression.
- `SeaplaneVR.Physics.CommandBridge.Validity`: NaN, range, neutral reset, bounded
  age, future solver stamp, expiry and wrong body generation.
- `SeaplaneVR.Physics.CommandBridge.ResetBarrier`: missing/pre-integration/faulted
  acknowledgements, same-frame resume and wrong epoch.
- `SeaplaneVR.Physics.CommandBridge.Retirement`: distinguishes stopped, queued,
  detached, in-flight and destructor-acknowledged states.

These are protocol controls. Even a future pass would not prove threaded SPSC
stress, actual callback frequency, allocation behavior or engine lifetime. The
required-tests catalogue is unchanged. No engine, UBT, automation, MCP or runtime
process was run while preparing this source candidate.
