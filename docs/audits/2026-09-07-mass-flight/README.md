# Current-mass flight and float displacement audit

The measured float-volume correction prevents the observed capsize, but **takeoff still fails**.
This is an incomplete development aircraft, not a playable-journey or visual acceptance.
Unreal remains the only runtime; Blender is used for assets and geometry measurement.

## What was exercised

The rendered Chaos campaign now loads the saved journey DataAsset, verifies its native
full mass frame, and records engine RPM/intervention flags. The test pilot uses airspeed
PI feedback instead of the retired instantaneous-thrust formula. It only writes ordinary
router inputs; no force, velocity, pose or attitude overrides are used during flight.
Existing climb/circuit/engine-off landing thresholds are retained.

| Attempt | Native result | Observed consequence |
|---|---|---|
| `p3-mass-flight-c1`, PID24896 | FAIL,60.0003 simulated seconds,exit255 | Rolled over during acceleration;17.157m/s peak; no takeoff |
| `p3-mass-flight-c2`, PID29724 | FAIL,60.0012 simulated seconds,exit255 | Remains upright,maximum roll magnitude4.851deg;14.322m/s peak; nose settles near-8.26deg despite full elevator |

Both runs use the actual1400kg/full-COM/inertia profile and completed Chaos observations.
No engine fuel-limit/overspeed intervention was observed; peak shaft speeds1923.61 and
1921.54RPM. This observation statement does not certify every unobserved physics substep.
Cycle1's floor assertion was incorrectly relabelled body datum; cycle2 restores the correct
COM label and adds `com_altitude_m`. The plotted `z_m` is the body origin; native flight
altitude/thresholds use COM. Initial spawn COM altitude1.7467m is not takeoff evidence.

![Current-volume flight trace](raw/gates/p3-mass-flight/trajectory-2.png)

## Measured cause and saved change

Blender MCP23188 measured the existing86-object source491bf412 without geometry edits or
saving. Hull and both floats are closed, consistently wound manifold meshes. Signed
triangle integration agrees with independent Blender BMesh volume within1e-6m3:

| Mesh | Enclosed volume,m3 | Previous simulation effective volume,m3 |
|---|---:|---:|
| Hull | 5.493131935 | 3.060140 |
| FloatL | 0.159983754 | 0.080000 |
| FloatR | 0.159983754 | 0.080000 |

The production SI kernel, compiled as a static diagnostic probe, supplies the original
hydrostatic moments. A separate clipped closed-mesh volume/centroid calculation has
three analytic partial-box controls and three full-mesh controls. Solved heave/pitch
residuals stay below0.000565N/Nm. At-10deg roll, restoring moments are638.41Nm for the old
native data,3989.40Nm with doubled float volume, and4796.81Nm for closed geometry.
The doubled diagnostic uses0.16m3; the saved candidate uses the exact measured float value,
rounded once to the native float0.15998375415802002. The plot's `native_current` label
means the frozen **pre-correction** baseline; no diagnostic null was applied to the game.

![Static restoring-moment comparison](raw/gates/p3-mass-flight/hydrostatic-comparison-1/righting.png)

Unreal MCP31472 PREFLIGHT/APPLY1 and fresh38832 AUDIT1 explicitly save/verify only the two
float-volume properties. Shared DataAsset SHA changes5451ed08 to
`c4df83fdf6929ae0043b3eb9ee26050aadeb724405d9879d50ba21557322fbbe`.
All other DataAsset properties, all three complete worlds and all other1080 Content
packages remain unchanged. Mass, COM, inertia, thrust station, hull panels, planing,
drag, geometry and inputs are preserved. Both editors close normally; the clean owned
background Blender process is terminated. Its first close guard refused a timestamp
reparse; the existing typed-UTC helper verified the exact original owner before close.

The current Content baseline is [baseline.json](baseline.json). The three map/world
baselines remain the tachometer audit. The legacy mass-application receipt must not
silently override the current saved baseline in the live mass observer.

## Validation and limits

Build1 succeeds7.99s; build2 succeeds7.56s. Current compiled proof:
`13d0ede3bfd03e4867f9da7a05bae50021a8b6d94b89aa9b7ee84ab68200c339`.
The focused rendered runs above correctly fail. Broad native13320 exits0 with27 successful
test assertions:26 clean successes and one AdapterExecution success containing an unrelated
HTTP3s connectivity timeout warning. Do not report a warning-free run. Inputs remain
unchanged. Host reader40 controls and reporting-gate13 controls pass; selected Chaos
is CURRENT_FAIL and the six other selected rendered campaigns remain UNVERIFIED.

The remaining failure is powered nose-down water running. At the end of cycle2,
about7186N thrust and6998N water drag coincide with full elevator,-8.26deg pitch,
zero planing lift and negative aerodynamic lift. The elevator spans bodyZ0.72..0.78m
while the propeller centre isZ1.95m/radius1.2m; strong uniform elevator propwash is not
justified by that geometry. No such control boost, trim expansion or artificial torque
was added. Current approximate hull displacement also sits about0.287m below the closed
geometry equilibrium at zero roll. Even the measured geometry has small-angle instability
near upright; it must not be described as proven dynamically stable.

**Next:** replace/validate the approximate hull hydrostatics against measured geometry and
resolve powered pitch balance before spending flight cycle3. Keep the same campaign2/3;
no automatic retry or relabelled cycle. The earlier level-flight worksheet remains complete
at3 invocations and is not rerun by this separate capsize investigation. All parked taxi,
departure-depth, water-art, foliage-detail and old startup/gangway caps remain unchanged.
No new package, populated journey/return, physical Sense, moving stereo, AAA or90Hz acceptance.

## Retention

[payloads.json](payloads.json) binds the raw client reports/trajectories, MCP measurements,
saved-asset backup, native/host receipts and source snapshots. Rebuildable diagnostic
DLL/object/linker outputs are omitted; their source, compiler command, input header and
hashes are retained. Source comparisons and hashes, rather than native return text alone,
establish what changed. Six unrelated tracked modifications are preserved.
