# Pure flight evaluator candidate — 2026-09-05

The isolated kernel compiles with the installed MSVC host compiler and agrees with
the source-bound SI reference across 312 cases and 86,892 scalar/vector values.
Another 54 longitudinal comparisons agree with the previously committed plant
analysis. Invalid snapshot/command/time, dry-axis signs, angular damping, disabled
water, local water time, immutability and delta-independent force controls pass.
Deliberate pitch-sign and water-pressure mutations are rejected. This is host
evidence only; no Unreal build, engine run, physics callback or acceptance gate ran.

The reference tolerance is `0.003 + 5e-5 * abs(expected)` per numeric field, allowing
the existing float scalars to differ from the independent double SI reference.
The largest error uses 39.35% of that allowance. Wet/clamp/panel counts match exactly.
The largest aggregate force error is 0.0274 N and torque error is 0.0378 Nm.
The reported maximum absolute error (1.866) spans mixed units including high-load
panel pressure power; it is not an aircraft position or trajectory error. The two
mutation controls establish that the comparison detects changed physics, not just
matching counts. Results bind the compiler, exact input stream and all relevant
source hashes.

## Code boundary

- `Public/Flight/SeaplaneFlightKernel.h` and its private `.cpp` use standard C++ only.
  Rigid state, normalized command, tuning, water and output are trivially copyable
  values with fixed capacity (16 panels, 16 curve keys). There are no UObject reads,
  engine containers, body handles, allocations, ownership pointers or force calls.
- `Evaluate` consumes the **pre-integration** body-origin/COM state in metres,
  COM linear velocity in m/s, world angular velocity in rad/s and a unit body-to-world
  quaternion. Forces are N, torques about the COM are Nm. Gravity and the engine's
  existing body angular damping remain engine responsibilities.
- `SampleWater(snapshot, panelPositionM, solverTime, sample)` is the pure per-panel
  boundary. The current snapshot supports a flat horizontal plane and uniform
  flow, with one reference time; explicit disabled water contributes no wrench.
  Unsupported modes fail. Future generated waves belong behind this boundary.
  No WaterSurfaceSubsystem or provider was changed.
- `SeaplaneFlightSnapshots::CopyTuningOnGameThread` is a separate GT-only adapter:
  copy all 38 data-asset scalars, hull extent, panels and curve to a local candidate;
  reject overflow, nonfinite values and invalid physical constraints; publish the
  entire value only after validation. Failure leaves the destination unchanged.
  The copier awaits Unreal compilation; the host check verifies all scalar copies.
- Output includes the pre-integration sampled state and matching solver timestamp,
  individual panel wrenches, immersion, displacement, pressure and drag. It is not
  a completed body pose for seat/presentation interpolation. Scalar force-category
  telemetry remains pre-clamp, as in the plant; aggregate/panel wrenches are clamped
  and the count explicitly records each clamp. Pressure-relative power is measured
  before clamping and must remain non-positive.

The equations preserve plant commit `ceafb780c0fddacf4401ab2a766c4d0968ff8e4f`.
No tuning or acceptance threshold was changed by this extraction. The separate
diagnostic pilot commit remains a separate integration decision.

## Atomic integration sequence

1. Combine the plant, this kernel and the independently prepared Chaos bridge in
   an isolated integration checkout. Copy tuning on the game thread, explicitly
   reject non-unit body scale, validate the actual water provider and snapshot it;
   unsupported/non-flat providers cannot silently become flat water. Register only
   after all validation succeeds. Freeze tuning/water values for that registration.
2. Replace the existing `AddCustomPhysics` path and its force-equation body with
   the bridge **in one change**. The current component remains the only active
   submitter until then; this candidate adds no call to `Evaluate`. Do not keep
   legacy `Hydro->Accumulate` or legacy AddForce/AddTorque active beside the bridge.
3. The bridge owns solver/body access, SI conversion (force ×100, torque ×10000),
   command publication, output ring and callback lifetime fence. Commands contain
   normalized values only. The kernel has no game-world clock. A failed Evaluate
   returns a zero wrench and explicit failure status; reject the run, not just the
   step. Verify the adapter's force pairing and retirement behavior independently.
4. Publish coherent completed-step telemetry for the pilot, test and seat; keep
   the pre-integration sample tagged accurately. Move pilot/test deadlines to the
   same solver clock and establish post-integration pose publication. Do not infer
   a solver substep from callback count or engine-frame elapsed time.
5. Root runs `unreal/SeaplaneVR/BuildScripts/BuildEditor.ps1 -NoUba` only after the
   integration source is frozen. First test known dry-body force/torque impulse,
   frequency invariance, command edges, finite output and callback retirement;
   then water passive pressure, static buoyancy and axis authority, then the
   unchanged flight assertions with diagnostic pilot evidence kept separate.
   No broad suite is needed until these focused integration checks pass.

## Reproduce host evidence

```powershell
python docs/audits/2026-09-05-flight-kernel/check_kernel.py --mutation-controls
```

The checker creates temporary source/build files, calls only the standalone MSVC
compiler, runs a standard console executable, and cleans its own temporary folder.
It does not include UE headers, call UBT, start an editor, alter runtime assets or
write gate evidence. The compiler location is explicit in the script for this host.
Raw source hashes can change with checkout newline policy; regenerate host evidence
after integration rather than promoting this isolated report as fresh engine proof.

Open limits: Unreal ABI/UHT compilation, real Chaos force pairing/lifetime behavior,
authored tuning provenance, water waves, full six-axis stability, terrain/collision,
flight-test solver clock, manual controls, PSVR2 device input and visual quality.
