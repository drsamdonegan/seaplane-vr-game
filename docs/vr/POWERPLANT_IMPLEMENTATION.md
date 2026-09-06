# Stateful powerplant migration

Status: runtime candidate implemented, 2026-09-07. Production now uses solver-owned
Off/Prime/Crank/Run/Stop, shaft inertia, blade-element/momentum loads, thrust-position
moment, mount reaction and rotor angular momentum. The visible hub reads completed
shaft phase/RPM. The [tachometer](../audits/2026-09-07-tachometer/README.md) now reads
completed shaft RPM, with native startup/coast and a stationary production image. Flight, water and visual
acceptance remain open; the old force-model flight pass cannot accept this revision.
See the [implementation audit](../audits/2026-09-07-powerplant/README.md) and
[versioned estimated design](powerplant-v1.json). This is not a final aircraft design freeze.

The [mass/COM migration](AIRCRAFT_MASS_PROPERTIES.md) now supplies the production
full inertia tensor and an explicit aerodynamic moment reference. The propeller
body station is unchanged; its live height above COM is about1.200245m. Current
force-model flight and water acceptance remain required.

## Historical preflight starting point (before this implementation)

Read-only Unreal MCP in editor 11028 returned the actual production DataAsset:
1,400 kg, density 1.225 kg/m³, 8,000 N maximum thrust, 0.5 falloff, 90 m/s reference
speed, 1,900 visual maximum RPM and a 2.4 m propeller. The saved PropHub is at
(-0.95, 0, 1.95) m in the body frame; the disc centre has the same height.
The saved box has zero COM nudge. Its editor mass override is disabled: the saved
100 kg override field is **not** evidence of the live runtime mass. Re-read the
configured Chaos mass, COM and inertia before accepting the new force model.

The current kernel adds thrust along body +X at the COM and has no shaft state,
power limit, propeller load or engine reaction torque. The presenter reconstructs
throttle from that thrust and independently smooths a visual RPM. A new tachometer
must not consume that reconstruction.

`BuildScripts/Engineering/powerplant_preflight.py` binds the MCP results, source,
runtime module audit and saved packages, and emits a CSV, JSON and plot. Its ideal
disc calculation uses momentum and wake-energy identities from
[NASA's propeller thrust explanation](https://www.grc.nasa.gov/WWW/K-12/BGP/propth.html).
For axial speed V, induced speed vi, density rho and disc area A:

```
T = 2 rho A vi (V + vi)
minimum shaft power = T (V + vi)
shaft torque = shaft power / angular speed
thrust-position moment = (prop position - live COM) cross thrust
```

These are ideal lower bounds, not an aircraft rating. The independent energy-flux
calculation agrees; using T·V alone fails because it omits wake energy, including
all shaft power at rest. At 0/50/90/120 m/s, the current thrust law needs at least
214.929/340.062/375.383/491.743 kW. Its constant 4,000 N tail above 90 m/s has no
finite shaft-power ceiling. A rated-power model must not preserve that tail blindly.

With COM at the design box origin, the omitted thrust-position moment is +15.600
kN·m about physical body Y at full static thrust, and +11.267 kN·m at 50 m/s.
Unreal's positive Y angular-vector rotation pitches the nose down. Do not pass this
physical cross product through the aerodynamic coefficient sign conversion twice.
These are calculated loads, not observed aircraft rotations or a measured live COM.

## Implemented model and remaining work

`FSeaplanePowerplantDesign` exposes versioned data on the assigned aircraft DataAsset.
The immutable snapshot receives every torque/inertia/blade parameter before callback
registration. Unreal MCP in editor30272 reads the actual production asset and confirms
version1,450kW,1900 rated/600 idle RPM,12kg·m² inertia,2.4m diameter and physical
-X rotation. These are inherited class defaults on the existing asset; no asset write
was necessary. Both complete saved worlds/all1,079 Content packages are unchanged.
The JSON identifies units, confidence, derivation and candidate review bounds.

Eight radial midpoint elements use fixed geometric pitch, linear chord taper and
bounded approximate section polars. A26-iteration bisection balances blade thrust
with uniform axial momentum. Each sample checks shaft work minus axial disc work
against dissipated profile work. A predictor/corrector integrates shaft torque and
inertia; the aircraft receives interval-average loads once per actual solver step.
The final shaft RPM/phase is separately published for presentation. No measured blade
table, tip-loss/swirl model, full piston thermodynamics or aircraft calibration is claimed.

The propeller inflow includes body angular velocity at its measured station and the
live COM offset. Thrust-arm and gyroscopic cross products use physical angular-vector
axes; only aerodynamic coefficient moments receive the existing sign conversion.
Native free-body readback confirms the SI thrust/torque conversion and pitch/reaction
signs using actual mass/COM/inertia. Full production mass/inertia and flight-envelope
acceptance remain required.

Ordinary switch-off and neutral epochs cut start/fuel commands while retaining shaft
momentum and passive propeller loads. A neutral acknowledgement means commands are
neutral, not that thrust or RPM is zero. Existing trim persists too. Spatial recovery
retires the old body and creates a fresh generation with a stopped shaft; this remains
an explicit nonphysical recovery under the existing fade, not normal engine stopping.
Boarding/exit, gangway operation and mooring require the switch off, throttle zero and
fresh completed shaft data with RPM≤5 and no Prime/Crank/Run state. A retained zero-RPM
record fails closed if the solver clock advanced without publication. The actual
producer-stall regression verifies refusal and recovery.

Overspeed warning/fuel reduction are reported. Numerical domain/start-timeout/overspeed
faults reject the entire candidate step with an explicit powerplant status; no force
is silently capped into a successful flight result. The non-reversing crank boundary
also reports its reaction. Body motion is never overwritten by the engine.

The sixth needle and RPM legends are authored through Blender MCP and saved through
Unreal MCP in production and both instrument-bearing fixtures. All27 editor tests pass;
the native presenter follows shaft startup and180 shutdown observations without snapping
to zero. A stationary native production image shows all six needles.

Remaining: actual moving hub/tachometer pixels and stereo, complete production mass/inertia/trim/water
and flight revalidation, realistic tracked cockpit operation, audio/VFX and current
packaged PSVR2 journey. Existing parked campaign caps remain binding.

## Migration checklist and acceptance requirements

1. Version the powerplant design data. Supply documented estimates or sourced values
   for the brake torque/power curve, idle/rated/redline speed, starter torque and
   crank threshold, shaft/prop inertia, rotation sense, propeller diameter and
   load/thrust curves, and body-relative thrust station. The worksheet supplies
   constraints, not measured engine or propeller calibration. Emit the corresponding
   source JSON; author assigned DataAssets only through Unreal MCP with fresh readback.
2. Keep Off/Prime/Crank/Run/Stop state, angular speed, phase and integrator history
   inside the existing solver-owned POD state. Quick start must traverse valid states.
   Advance angular momentum from engine torque, propeller load and mechanical loss;
   do not animate RPM toward a throttle target and feed that back as physics.
3. Evaluate propeller thrust and load from actual shaft speed, density and axial
   inflow. Include startup, coast-down and adverse inflow. Use finite numerical
   domains, an overspeed indication and explicit fault bounds. Record every clamp
   or fault; no silent speed/force intervention may qualify as a flight pass.
4. Aggregate thrust-position moment, shaft reaction and applicable rotor angular
   momentum with aero/hydro into the existing single SI force/torque submission.
   Verify signs by actual free-axis response and angular-momentum accounting.
   The standard torque/inertia integration and advance-ratio coefficient approach
   are described by [JSBSim's propeller model](https://jsbsim-team.github.io/jsbsim/classJSBSim_1_1FGPropeller.html).
   No JSBSim code, tables or aircraft calibration have been imported by this preflight.
5. Distinguish an ordinary engine switch-off and physical coast-down from the
   existing neutral-epoch and spatial-recovery contracts. Specify and test the
   resulting shaft state, residual loads, reset acknowledgement and rearm behavior
   before replacing the current immediate zero-thrust assumptions. Audit boarding,
   gangway, mooring, exit and recovery checks that currently trust the input switch:
   a switch being off cannot prove that a coasting propeller is safe.
6. Publish completed engine mode/RPM/phase/torque/thrust and fault state through the
   existing output records. Replace visual RPM reconstruction with those completed
   values. Author the sixth needle and revised RPM legends through Blender MCP,
   import/apply through Unreal MCP, retain DATA validity behavior, and verify moving
   rendered/stereo visibility. Audio/VFX can consume continuous normalized values.
7. Build the editor and run focused engine/bridge/lifetime tests, then applicable
   mass/COM/inertia, trim, hydrodynamic and flight regressions. A power/propeller
   design revision invalidates earlier force-model acceptance. Preserve all native
   failures and existing campaign caps; any new campaign must have a distinct,
   necessary contract, rather than serving as an extra parked taxi attempt.

The full goal still requires the populated shore-to-flight-and-return journey,
realistic controls, reference-quality visuals, current packaging and actual PSVR2
acceptance. A passing powerplant worksheet does not satisfy any of those milestones.
