# Flight component integration — isolated checkpoint

2026-09-05. This is an isolated B source/runtime checkpoint, not a playable-map, graphics, PSVR2, performance or calibrated-flight acceptance.

The component now defaults to the measured synchronous Chaos adapter. Only `-SeaplaneLegacyImmediatePhysics` selects the named legacy immediate diagnostic route on the old diagnostic aircraft. The independent journey aircraft uses the shared kernel, one flight component and one physics body; it owns no player/XR rig. Root's explicit `-flat` Explorer source and exact R wave/facade commits compile here; generated waves remain inactive. The immutable water snapshot explicitly rejects nonzero wave amplitudes.

GT PrePhysics publishes bounded POD commands using the solver clock. A reset clears the router, advances input epoch, and requires a completed neutral acknowledgement before a later frame can resume. Focus deactivation holds neutral; reactivation resets. Neutral sleeping bodies produce truthful completed records without force submission; a fresh command/reset wakes through public body/proxy APIs. A managed box body retires the callback before TermBody; EndPlay/world teardown also detach before releasing callback storage. Solver acknowledgement owns final deletion. Callback-owned buffers and kernel values are fixed storage, with no project allocation calls in the callback; an actual allocation trace has not been collected.

GT PostPhysics separately reads the contact-solved body pose and velocity and publishes the shared `FCompletedPhysicsStep` contract. Kernel rigid state remains pre-integration. Epoch resets preserve solver continuity; a future prepared wave run still requires the R facade's retirement/reprepare policy. No world-time substitution or wave material activation occurs here. Invalid source snapshots/clock or body failures stop this component until explicit reconfiguration; fault recovery beyond the measured reset/focus path remains a limit.

## Actual validation

- Build1: PID37476, 83.89s, UHT/compiler/link PASS, 25 actions; every compile/link action had NoUba. Source/config hashes unchanged.
- Focus1: PID35768, native255, exact8 tests reported; original6 PASS, component assertions PASS with one contextless-world teardown warning, torque COM assertion FAIL. Raw failure evidence is retained.
- Build2: PID13864, 14.50s, PASS after fixture-only corrections.
- Focus2: PID35712, native0, all8 exact identities Success, zero errors/warnings, fresh reports and adapter JSON, all required source/config/module hashes unchanged.

The fixture correction creates a real world context for its actor teardown and derives independent hydro force/COM expectations from the measured pre-step rigid pose instead of assuming a GT teleport had already become the consumed PT pose. It does not change force budgets, physics equations or assertion tolerances.

Exact identities: `SeaplaneVR.Physics.CommandBridge.{Queue,Epoch,Validity,ResetBarrier,Retirement}`, `SeaplaneVR.Physics.AdapterExecution`, `SeaplaneVR.Physics.FlightComponent`, `SeaplaneVR.Physics.TorqueComImpulse`.

The component consequence test uses explicit real pre/scene/post boundaries: one 1000N force path on 1000kg, reset acknowledgement, stable sleeping, command wake, body recreation/new generation and retirement before world destruction. The existing adapter test repeats measured 60/90/120Hz intervals plus a clamped hitch and retirement. No renderer pacing is implied.

The torque test measured COM X=10cm and inertia Y=866666.625kg·cm². Expected torque -4.41420980545Nm; expected/actual angular velocity -5.09331949308e-5 / -5.09331948706e-5rad/s. Expected/actual vertical velocity 0.000490467779724 / 0.000490467820782cm/s. This proves single SI force/torque conversion and the COM arm in a real solver step.

## Remaining integration

Actual desktop WorldTick/input/shore-board-flight smoke, authored input/aircraft/traversal/berth assets, gangway stow/occupancy interlocks, graphics and headset testing remain unverified. The current fixed dock fixture still needs explicit MoorToggle departure and guarded berth re-moor. The diagnostic pilot still needs completed-step clock consumption. Body component re-registration without Configure, allocation tracing and broader map/GC stress are not accepted by these tests.

Reports under this directory are immutable historical bytes for the sources identified by each run. Later edits do not leave these bindings current. No required-test manifest or product gate is promoted.
