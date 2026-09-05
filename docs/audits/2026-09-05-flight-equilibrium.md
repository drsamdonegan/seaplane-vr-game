# Flight.Smoke: measured water-drag equilibrium, 2026-09-05

The completed run of 13 required tests has **coverage PASS / product FAIL**. The aircraft does not take off.
The current equations reproduce its measured terminal state almost exactly: **20.96 m/s,
−1.12° pitch, 493 N lift**, with four wet probes. This is a force-model constraint as well
as an input-sign problem; replacing the Chaos callback or increasing the run duration
alone will not remove that steady equilibrium.

This is a host-only diagnosis. No runtime, harness, content, coefficient, acceptance
threshold or existing gate artifact was changed. Analytical counterfactuals below are
predictions, not executed engine tests or flight acceptance.

## Evidence and reproduction

- [Analysis script](2026-09-05-flight-equilibrium/analyze.py), dependency-free Python;
  [bound results](2026-09-05-flight-equilibrium/results.json).
- Current evidence: `gates/test_coverage.json`, generated `2026-09-05T01:14:15.002684Z`,
  exactly 13 identities; Flight.Smoke is the sole product failure.
- Flight attempt `2a224a6d-97b9-45a0-9fd5-802d81293706`, completed
  `2026-09-05T01:12:59.6959502Z`; evidence complete and inputs unchanged, process exit code 255,
  test duration 60.0663 wall seconds, three assertions failed.
- Trajectory SHA256 `5e57fe296d18a7e8378b1f4ef77b56d875ccc2c43276be5a2e408ca5cf1770da`;
  report SHA256 `120583ac27702255136e863d74b811618dc63293a3260dd442853f30c9619ae3`.
- Results bind the coverage/flight/report/log/trajectory, manifest, actual runtime/test
  DLLs, map, aircraft defaults, model/hydro/pilot/test/router/provider sources, all project
  INI files, engine build metadata and clock/sign source, and the analysis script itself.
  The collector rejects stale run/source bindings and changed equation implementations.

Reproduce from G while the recorded source and evidence remain current:

```powershell
python -B docs/audits/2026-09-05-flight-equilibrium/analyze.py
```

The script only reads inputs and writes its own `results.json`. It requires the failed
product result, the complete 13-test coverage, the confirmed defaults path and a stable
powered four-probe plateau. It solves horizontal force and pitch-moment balance with
heave eliminated by vertical force balance. It rejects roots outside four partial
immersions or above the per-probe force clamp. It does not simulate engine transients.

## What the runtime actually showed

The log says **“no DA assigned, using class defaults”**. Therefore the active coefficients
are [SeaplaneAircraftDataAsset.h](../../unreal/SeaplaneVR/Source/SeaplaneVR/Public/Flight/SeaplaneAircraftDataAsset.h),
not an authored DA or a presumed JSON override. The header mentions `s21_flight.json`, but
that file is absent from this checkout. This must be resolved before a data-tuning cycle.

| Observation | Recorded consequence |
|---|---|
| Full throttle starts around wall t=2 s | Speed rises, initial pitch dives to about −13° |
| Rotation input takes effect around wall t=7.5–8 s | Pitch moves farther negative; lift falls from about 710 N to 493 N |
| Wall t=15–27 s | Stable 20.96 m/s, −1.12° pitch/AoA, −0.01 m body altitude, 7068 N thrust, 493 N lift, four wet probes |
| Engine cuts between wall t=27.5–28 s | Speed decays; four probes remain wet |
| End of run | Body is still on water; positive pitch near 1.3° is late settling, not successful rotation |

The test accumulator reports max speed 21.0 m/s, max altitude 1.1 m and pitch range −13.3..1.3°.
The “back on water” assertion is conditional on first reaching the climb target, so its
failure does not independently prove a bad touchdown: the aircraft never flew. Initial
telemetry is dry and stationary at roughly 1.05 m for over 1.5 wall seconds despite enabled
gravity. That warrants a collision/support/sleep inventory of the test start; the CSV
does not identify the supporting object. Its initial height is not climb performance.

## Why thrust cannot overcome the water

[Flight model](../../unreal/SeaplaneVR/Source/SeaplaneVR/Private/Flight/SeaplaneFlightModelComponent.cpp)
uses mass 1400 kg, wing area 17.85 m², air density 1.225, `CL=0.2+5*alpha`, capped at 1.4,
and `T=8000*(1−0.5*V/90)` at full throttle. At the recorded state:

- Weight is 13,734 N; wing lift is only about493 N, or 3.6% of weight.
- Thrust is 7068.6 N, including about −137.6 N vertically at the negative pitch.
- Four probes must supply about 13,379 N buoyancy. Each contributes
  `5886*immersion` newtons, so summed immersion is about 2.273, mean 0.568.
- [Hydrodynamics](../../unreal/SeaplaneVR/Source/SeaplaneVR/Private/Water/SeaplaneHydrodynamicsComponent.cpp)
  applies horizontal drag per probe `immersion*(40*V+5*V²)`. Summing gives 6896.2 N
  water drag, plus 171.1 N aerodynamic drag: essentially all horizontal thrust.

Solving these same equations and the probe moments yields 20.955915 m/s,
−1.115578° pitch, Z=−0.014456 m, lift 492.83994 N and thrust 7068.625998 N.
Differences from the CSV plateau mean are −0.004085 m/s,  +0.004422°,
−0.16006 N lift and  +0.62600 N thrust. These are within CSV rounding.
Probe immersions are 0.63444, 0.50594, 0.56630, 0.56630; no force clamp is active.

The present water model has hydrostatic lift, vertical damping and immersion-scaled
horizontal drag. It has **no dynamic planing lift, step-pressure transition or planing
pitch moment**. A shaped visual hull/step does not change these probe equations.
Angular damping and probe damping vanish in the steady-state calculation; changing
them may alter transients but cannot remove this particular zero-rate balance.

At 20.96 m/s even `CLmax=1.4` supports only 6724 N, under half the weight. Wing-only
support requires `CL≈2.86`, beyond the cap. The same mass/wing/CLmax implies a wing-only
minimum speed 29.95 m/s. At 40 m/s the wing needs `CL≈0.785`, or about 6.70° AoA, to support
weight without vertical thrust. These are level-force calculations, not measured stall
speeds; they explain why boosting `CL0` to force this smoke green would distort the model.

## Why the elevator barely changes the nose

Current positive pitch input 0.35 commands 7° elevator. The declared nose-up moment is
submitted with `PitchTorqueSign=+1` about body+Y. Unreal's positive angular-vector Y
direction is opposite its positive Rotator pitch convention; see the bound engine
`Rotator.h` comments. The observed nose-down response agrees with the predicted sign
error. A dry, isolated axis test is still required before adopting a sign value.

All wet probe depths resist rotation. The small-angle, heave-free hydrostatic pitch
stiffness is about 128,433 N·m/rad. Horizontal probe drag acts about 0.55 m below the COM,
adding a substantial nose-down moment. Current aero pitch torque is about +1188 N·m
in body Y. Reversing its sign helps, but does not provide takeoff attitude.

| Analytical steady state, no engine test | Speed m/s | Pitch ° | Lift N |
|---|---:|---:|---:|
| Current sign +1, pitch input 0.35 | 20.9559 | −1.1156 | 492.8 |
| Only sign −1, same input 0.35 | 21.4756 | −0.0484 | 987.2 |
| Sign−1, full pitch input 1.0 | 21.9120 | +0.7502 | 1393.5 |
| Sign−1, input 0.35, only quadratic drag halved to 0.005 | 28.8489 | +0.3538 | 2100.8 |

The last row is a diagnostic sensitivity prediction, not a proposed production setting.
It shows that reducing drag alone still leaves rotation/lift deficient. Roots assume
flat water, horizontal speed, zero vertical/angular rates, original probe geometry,
COM at body origin and no external contacts. They are not stability proofs.

## Clock and callback defects are separate

[Scripted pilot](../../unreal/SeaplaneVR/Source/SeaplaneVR/Private/Flight/SeaplaneScriptedPilot.cpp)
accumulates world `DeltaTime`; [FlightSmokeTest](../../unreal/SeaplaneVR/Source/SeaplaneVRTests/Private/Flight/FlightSmokeTest.cpp)
measures `FPlatformTime::Seconds()`. Engine `BaseGame.ini:198` sets
`MinUndilatedFrameTime=0.0005`; `WorldSettings.cpp:338–342` clamps world delta to that
minimum. An uncapped fast NullRHI run can therefore advance world time faster than wall time.

The CSV has callback counts, not measured simulation time. Counts multiplied by 0.0005
bracket the expected pilot edges: at wall 7.5–8 s the proxy is 11.838–12.603 s; at
wall 27.5–28 s it is 44.357–45.1735 s. This strongly explains the 12 s elevator key and 45 s
engine-off key arriving early in wall time, but remains an inference until both clocks
and consumed inputs are logged. The current test also cuts the engine at 45 world seconds,
where the runbook P0 smoke description specifies 60; reconcile the schedule explicitly.

The [Chaos execution-path audit](2026-09-05-chaos-execution-path.md) independently shows
UE 5.8.2 `AddCustomPhysics` is an immediate scene-frame callback here, not the required
integration-substep hook. The large count does not prove substeps or a teardown fence.
Fixing that bridge is necessary for invariance and lifetime safety. The reproduced
zero-rate force equilibrium would nevertheless remain with identical coefficients.

## Bounded P1.H experiments

Follow the runbook's at-most-three cycles per independent sub-item and one change per
cycle. Preserve failed gate evidence; use separate diagnostic outputs until the actual
flight gate passes. Keep 40 m/s and 100 m within 60 s, return by 170 s, no NaN/fall-through and
nose-up response. Keep G-FLIGHT-1's stall 28–34 m/s and other envelope limits; do not
replace them with a weaker takeoff criterion.

1. **Prove the adapter and consistent time first.** Use the existing one-body API spike
   plan: measured integration hook/delta, explicit mass/COM/inertia readback, callback
   lifetime fence and one force/torque application. Compare identical simulation time
   at different render rates. Log wall time, world time, solver time/step ID, callback
   delta/count and input epoch/consumed values. Drive pilot and flight deadlines from
   one verified simulation clock; retain a separate wall watchdog. Do not use callback
   registration count as proof. Relevant files are FlightModelComponent, ScriptedPilot,
   FlightSmokeTest and the new bridge/spike required by runtime spec §9.4.
2. **Measure pitch sign with water removed from the fixture.** At a known initial
   velocity/attitude, compare neutral and a bounded positive pitch input, recording
   body torque Y, angular velocity Y and Rotator pitch. Expected current direction is
   negative pitch. After the one-axis proof, change only the sign mapping and repeat;
   damping must still oppose angular motion. Then rerun the flat-water diagnostic:
   sign-only prediction 21.48 m/s and approximately 0° is an explicit negative control
   against treating a sign fix as successful takeoff.
3. **Measure the water force and moment budget.** Verify actual DA identity/defaults,
   mass, COM, principal inertia, box/contact geometry and flat provider in the fixture.
   Add per-probe depth/immersion, buoyancy, damping, drag, lever arm and moment plus
   `Q/CL/CD`, aero/engine wrench, total wrench and actual control deflections to a
   coherent solver output. First reproduce the baseline above. If a coefficient
   sensitivity is useful, change only `WaterQuadDragCdA` to 0.005 in a separate diagnostic
   after the sign test; predicted 28.85 m/s with poor lift supplies a falsifiable result.
   Do not promote that value to production merely because speed increases.
4. **Implement the planned model, then test the whole circuit.** Data-backed hull
   displacement/hump/planing lift, wetted drag and center-of-pressure/step moments must
   let the actual hull unload and rotate; per-surface aero/trim must sustain the target
   AoA and stable flight. Author/assign the actual aircraft DA through Unreal MCP and
   bind its source. Test static flotation, controlled tow/taxi/rotation and isolated
   airborne trim before the full acceptance trace. Replace the present open-loop
   climb/cutoff schedule with a measured pilot only within the existing flight contract,
   then rerun current source-bound Flight.Smoke and the stronger P1.H/J circuit.

Outstanding: test-map initial support, actual COM/inertia, isolated sign proof, dynamic
planing/rotation, consistent solver clock, integration-hook frequency and lifetime.
None is PSVR2 device acceptance; the playable lagoon journey remains unverified.
