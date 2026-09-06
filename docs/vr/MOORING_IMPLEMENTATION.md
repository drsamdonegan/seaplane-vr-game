# Compliant mooring implementation

Status, 7 September 2026: native mechanical primitives and the separate adapter
request/acknowledgement/completion barrier pass. The production journey
still uses `DockTransitionFixture`, a fully locked constraint against the world.
`AMooringZone`, `UMooringComponent`, queued player capture/release and compliant
recovery are not implemented. This checkpoint does not complete section 9.7 of the
[runtime contract](../PSVR2_UNREAL_IMPLEMENTATION_PLAN.md#97-mooring-contract).

The subsequent [component candidate/berth audit](../audits/2026-09-07-mooring-component/README.md)
parks flight-component integration at3/3 and restores active native source exactly
to `e07d37b9`; restored27/27 tests are clean. The retained candidate reaches its
first actual world-ticked capture, then fails an exact-zero force/trim assertion.
Its intended100 semantic pairs and lifecycle cases are not verified. No fourth
attempt this pass; inspect the separate scalar residuals next work pass before
changing the gate. Current packaging/full audit and the bounded JSBSim fallback
assessment are now recorded in the 2026-09-07 audits. Continue independent zone,
player, clearance and recovery work within the existing caps; the component's
diagnosed integration belongs to an explicit later work boundary, with no fourth
attempt in its parked campaign.

## Implemented and verified

`SeaplaneMooringPhysics` provides a bounded capture planner and activation/release
of one reusable joint between the aircraft and a separate stationary kinematic
dock primitive. Capture preserves world Z, roll/pitch, vertical velocity and world
roll/pitch angular velocity. It aligns bow XY and heading only within the existing
50 cm / 15 degree limits, at speed strictly below 50 cm/s.

Energy accounting includes the native principal frame and full inertia tensor.
Removing world yaw velocity can increase rotational energy when inertia axes are
coupled; an independent counterexample verifies that such captures are refused.
The helper does not substitute squared speed for kinetic energy.

The constraint frame uses X along world up: linear X is free heave, twist is
limited yaw, and both swing axes allow rocking. Horizontal displacement is softly
limited and damped. Projection, mass conditioning, shock propagation and parent
dominance are disabled. Release breaks the existing joint without assigning a
pose or velocity. Candidate spring/damping/travel values are not a tuned berth.

The managed aircraft body now disables inertia conditioning on the body instance
and native Chaos body. Verification rejects conditioning even when mass, COM and
principal tensor still read correctly. Reconfiguration and body recreation retain
the correction. This applies to the production aircraft now; compliant mooring
does not. See the [checkpoint audit](../audits/2026-09-07-mooring-primitives/README.md).

## Live production finding

The subsequent [adapter bridge audit](../audits/2026-09-07-mooring-bridge/README.md)
adds a semantic capture/release edge to a new neutral epoch in the existing bounded
SPSC queue. Completed output carries a body-generation/epoch/sequence/kind token.
The adapter permits application only after the acknowledged frame, once per token;
explicit game-thread completion is required before neutral resume. Ordinary reset,
rejected publication, output faults and retirement revoke permission. The callback
only handles POD state and continues passive forces; it never touches a joint/zone.

Native adapter tests complete100 tokens across repeated integration substeps, plus
one cancellation, one rejected-publication case and one retirement. This uses the
isolated scene's explicit external frames. It does not exercise the production
component tick order, scene capture, fade or a physical joint during those100 events.
`USeaplaneFlightModelComponent` still needs the semantic ingress/hold/completion path,
followed by actual player/zone/recovery integration. Its ordinary reset path continues
to pass the broader suite. Current compiled proof is recorded in the bridge audit.

Fresh Unreal MCP simulation PID12652 observes 1,400 kg with the exact authored COM
and principal frame and native conditioning disabled. The old dock constraint has
all six axes locked, a null second body, and its own mass conditioning/projection
enabled. It is not the replacement tether.

The held body origin is Z=11.667 cm; actual bow is body (390, 0, 5) cm. At that pose,
completed buoyancy is 20,011.594 N versus approximately 13,729.31 N weight. The
fixture therefore supplies a substantial downward reaction. Inference: releasing
heave will change the berth pose, so the existing gangway cannot be assumed to
remain clear or reachable. Measure the settled current-model boat and actual pier
geometry through Unreal MCP before authoring the dock anchor or enabling boarding.
No saved pose, map, aircraft data or geometry changed in this checkpoint.

Independent stationary MCP probe1, fresh editor6640, now observes the release of
only the transient rigid fixture over20.004279 solved seconds/200 samples. Body Z
settles at20.971063cm (+9.304062cm), pitch4.918795degrees and roll0.702050degrees;
bow Z rises from16.667000 to59.392338cm (+42.725338cm). The last4.983434seconds show
zero motion. Buoyancy is13,864.835N. The dock/gangway collision remained active and
sleep/contact state was not instrumented, so this is a candidate berth observation,
not free equilibrium, boarding clearance or ten-minute bob acceptance. StopPIE and
the subsequent saved audit preserve all3worlds/all1081 Content. No anchor or geometry
has been authored from the measurement yet. Probe1 is complete; don't repeat it unchanged.

## Integration order and exits

The [berth-clearance audit](../audits/2026-09-07-berth-clearance/README.md) now
resolves the missing sleep/contact instrumentation. Production observation2 has
35 native BoardingStepVehicle impacts (net vertical impulse-427.769Ns), first
sleep at1.111s and final roll0.691601degrees. Explicit step-null observation3 has
zero notifications, first sleep0.941s, roll-0.001843degrees and bowZ59.405cm.
All other collision stays active; both settings are restored before StopPIE.
Neither observation proves unconstrained equilibrium or dynamic bob: almost all
of each20-second interval is asleep. This diagnostic sequence is complete3/3;
retain the first Python sparse-delegate preflight failure, with no unchanged fourth.

The step occupies world X8575..8605, Y-15335..-15265, Z84..100cm. Its outer edge
coincides with the60cm half-width box proxy. Read-only Blender MCP casts135 rays
through this strip at the null pose:134 hit the visible Hull, with sampled gaps
7.061..56.556cm. The saved86-object source is unchanged. These samples distinguish
the visible hull from the broad proxy; they do not prove all-aircraft or swept
clearance. Review a measured collision proxy and the full permitted rocking/heave
envelope before cutting the step or globally shrinking the aircraft body. Keep
render/query/vehicle geometry consistent. The null-pose body-relative shore exits
rise to Z154.660/158.943cm versus the dock top120cm, so validate the actual floor
and capsule route and use dock-referenced approach/exit geometry where appropriate.
Keep authored native mass/COM/inertia independent of any revised collision shape.

1. The bounded adapter token protocol is implemented and tested. In the next work
   pass, resume the retained component candidate after diagnosing its exact-zero
   residual; the current-pass3/3 cap stays parked. Add its production
   `USeaplaneFlightModelComponent` ingress, pending hold and completion path, then
   exercise actual tick scheduling. Record body generation, input epoch, request
   sequence and completed acknowledgement. Map owner/focus loss and body recreation
   to cancellation; never pass a UObject into the solver. The component must not
   publish its ordinary neutral resume while a scene transition is still pending.
2. Add the native zone with a level anchor, actual collisionless kinematic sphere
   and approach/clearance volumes. Add a component owning the one reusable joint
   and pending operation. Validate live authored mass including conditioning,
   actual bow/heading, water-relative speed, engine/propeller state, gangway and
   aircraft/exit clearance. The pure planner alone cannot authorize capture.
3. Revalidate after the completed solver acknowledgement. Hold the explorer fade
   and neutral input barrier, then apply the capture or release at the next
   PrePhysics scene-write boundary. Release never moves the aircraft. Capture must
   still be dissipative immediately before application. Finish the user prompt
   only after the resulting completed state is observed; a request is not success.
4. Route boarding, gangway, cockpit release and shore recovery through that same
   component. Recovery must stop installing the old fixed-world constraint and
   must allow the physically settled pose while preserving the existing clearance,
   input, tracking and lifecycle guards. Explicit diagnostic fixtures may keep
   their legacy setup, but cannot stand in for production acceptance.
5. Inspect production through serial Unreal MCP, author and save only the new
   zone/settings/bindings, then audit a fresh editor reload. Measure actual settled
   boarding/gangway/exit geometry. Use Blender MCP for a measured asset correction
   only if this observation shows one is required.
6. Verify ten-minute buoyant bob, bounded-tension release, 100 semantic capture/
   release cycles with one joint/event, lifecycle cleanup and recovery. Run the
   populated return/capture/lower/exit route, followed by current packaging and
   actual PSVR2/Sense checks. The existing 100 mechanical cycles are not these
   semantic cycles, a buoyancy soak, or player-route acceptance.

The flight campaign remains parked at 3/3. This integration does not authorize a
fourth flight attempt, a renamed replacement or a longer landing deadline. Existing
taxi, depth, startup, gangway and art caps remain in GAME-STATE. Full AAA visual,
moving stereo and native 90 Hz acceptance remain mandatory.
