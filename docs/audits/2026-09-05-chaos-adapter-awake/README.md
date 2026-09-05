# Awake Chaos adapter measurement — 2026-09-05

The isolated synchronous adapter spike **PASSes** after making its dry, zero-gravity
box explicitly `NeverSleep`, with GT setting readback on creation/recreation.
The runtime adapter and its fault checks were unchanged in this correction.
The [earlier sleeping-body failure](../2026-09-05-chaos-adapter-build/README.md)
is preserved; this fixture setting does not implement production sleep/wake.
The live flight component remains inactive with respect to the adapter.

The new bounded correction needed one build and one focused run. Build PID 37192
ran 04:35:11–04:35:24 UTC; native build succeeded in 12.05 s. Editor PID 37496 ran
04:35:47–04:36:03 UTC and exited 0. Source commit before the fixture change was
`e90ced030ea4c03c2e665274c23927970911a2ea`. The fixture source change is bound by the
fresh report's pre/post source/module hashes. Engine: UE 5.8.2-56702186.

All six exact identities succeeded with zero errors/warnings:

- `SeaplaneVR.Physics.AdapterExecution`
- `SeaplaneVR.Physics.CommandBridge.Queue`
- `SeaplaneVR.Physics.CommandBridge.Epoch`
- `SeaplaneVR.Physics.CommandBridge.Validity`
- `SeaplaneVR.Physics.CommandBridge.ResetBarrier`
- `SeaplaneVR.Physics.CommandBridge.Retirement`

The test uses a transient real physics world/body and explicit frame intervals,
not measured render pacing. Max substep is 0.00555555616 s, maximum four substeps.
Known thrust is 1000 N on a 1000 kg body, with zero gravity/drag/lift for this probe.

| Frame interval | Frames | Force callbacks | Per-callback delta | Integrated force time |
|---|---:|---:|---:|---:|
| 60 Hz | 12 | 36 | 5.555556 ms | 0.200000010 s |
| 90 Hz | 12 | 24 | 5.555556 ms | 0.133333337 s |
| 120 Hz | 12 | 24 | 4.166667 ms | 0.100000005 s |
| 60 Hz + 200 ms hitch | 12 | 37 | 5.555556 ms | 0.205555568 s |

The hitch is capped at 22.2222246 ms/four steps; excess input time is not claimed
as simulated time. Across all 121 force callbacks, max velocity error against
independent known-force integration is `3.32e-6 cm/s`; max completed GT position
error is `1.14e-7 cm`. The old no-force `AddCustomPhysics` diagnostic executes once
immediately on the GT in each of the 48 frames, with the physics-frame delta.

Every new callback record has a known physics context, completed post-integration
flag, current generation/epoch/sequence and zero faults. There are 111 worker-thread
records and 10 records with the game-thread identity while in physics context.
The callback does not request `RunOnFrozenGameThread`; this evidence does not prove
execution always occurs off the GT.

Each scenario passes two body recreations (eight total), retirement after a normal
scene step, absence of the old force afterward, and resumed force on the new body
generation. All four final teardown tickets are pending before world destruction
and retired afterward, without another project-issued simulation frame. Queued
registration followed immediately by removal before a callback also retires during
world/scene destruction. This uses `DestroyWorld` plus the public engine scene-release
path; it is not a production map-transition or GC stress acceptance.

The callback execution/force-pairing/lifetime choice is supported for this awake
synchronous path. General runtime activation still requires explicit sleep/wake,
force **and torque**/COM consequence checks, callback allocation measurement,
live command/water snapshot integration, completed presentation and end-to-end
flight smoke. These are outstanding implementation/verification, not additional
passes inferred from protocol tests. No headset, visual, performance or product
gate is promoted.

`focused-1/verification.json` validates native exit, fresh reports, exact identities,
case count, recreation/retirement results and unchanged pre/post source/config/
project/module/build inputs. `measurement-summary.json` is derived from the raw
`adapter.json`. `manifest.json` binds all archived payload bytes, protected by
`.gitattributes`. No DLL, PDB, map or content package is archived. This remains an
immutable historical checkpoint after later source changes.
