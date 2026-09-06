from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];S=ROOT.parent/'Seaplanes'
def read(p):return p.read_bytes().decode('utf-8')
def replace(p,old,new):
 s=read(p)
 if old.replace('\n','\r\n') in s:old=old.replace('\n','\r\n');new=new.replace('\n','\r\n')
 assert s.count(old)==1,(str(p),old[:75],s.count(old))
 p.write_bytes(s.replace(old,new).encode('utf-8'))
p=ROOT/'docs/vr/POWERPLANT_IMPLEMENTATION.md'
replace(p,'''Status: engineering preflight, 2026-09-06. The playable runtime still uses instantaneous
thrust and a separate visual RPM proxy. This document records the required migration;
it does not certify an implemented engine or change the product acceptance gates.''','''Status: runtime candidate implemented, 2026-09-07. Production now uses solver-owned
Off/Prime/Crank/Run/Stop, shaft inertia, blade-element/momentum loads, thrust-position
moment, mount reaction and rotor angular momentum. The visible hub reads completed
shaft phase/RPM. The authored tachometer remains INOP. Flight, water and visual
acceptance remain open; the old force-model flight pass cannot accept this revision.
See the [implementation audit](../audits/2026-09-07-powerplant/README.md) and
[versioned estimated design](powerplant-v1.json). This is not a final aircraft design freeze.''')
replace(p,'## Bound starting point','## Historical preflight starting point (before this implementation)')
replace(p,'## Required implementation sequence','''## Implemented model and remaining work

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

Remaining: actual moving hub/tachometer pixels and stereo, authored sixth needle and
RPM legends through Blender/Unreal MCP, complete production mass/inertia/trim/water
and flight revalidation, realistic tracked cockpit operation, audio/VFX and current
packaged PSVR2 journey. Existing parked campaign caps remain binding.

## Migration checklist and acceptance requirements''')
p=ROOT/'docs/PSVR2_UNREAL_IMPLEMENTATION_PLAN.md';s=read(p)
start=s.index('Status (');end=s.index('Runtime target candidate:')
opening='''Status (2026-09-07): incomplete Unreal development build. The
[stateful powerplant audit](audits/2026-09-07-powerplant/README.md) records implemented
shaft-driven thrust, startup/coast, reaction/offset moments, completed RPM/phase and
freshness-aware propeller interlocks. Numerical and native component/impulse tests
support this candidate; the authored tachometer, production force-envelope validation
and complete flight/return remain open. Prior rendered flight evidence predates this
force-model revision and cannot accept it.

Current production map is `ff410933…`. Recent canopy normals/palette/culling, dock
materials, gangway and instrument work are retained. The environment still falls
below the reference target. Neither mandatory milestone is accepted: there is no
verified current packaged PSVR2 shore-to-flight-and-return journey, nor approved
AAA visuals and measured native90Hz on the full route. The retained Development
package predates these changes. Unity is historical; Unreal is the only runtime and
Blender may author assets. Use their MCPs for scene/asset changes.

Live queue, ownership, evidence and parked caps belong to
[GAME-STATE](../../Seaplanes/docs/goals/GAME-STATE.md); exact execution belongs to
[GAME-RUNBOOK](../../Seaplanes/docs/goals/GAME-RUNBOOK.md). The
[execution audit](audits/2026-09-05-execution-audit.md) records the user's style/scale
clarification. The seven references are style/rough shape, never a scale constraint.

'''
s=s[:start]+opening.replace('\n','\r\n')+s[end:];p.write_bytes(s.encode())
start=s.index('Implementation preflight: [stateful powerplant migration]');end=s.index('\r\nImplement:',start)
new='''Implementation candidate: [stateful powerplant migration](vr/POWERPLANT_IMPLEMENTATION.md)
and [estimated version1 design](vr/powerplant-v1.json). Solver-owned start/run/stop,
RPM/inertia, torque/power, blade-element thrust/load, physical thrust station and
reaction/gyro moments are implemented. The actual production DataAsset readback
matches the new reflected defaults. Native component and free-axis impulse evidence
does not replace production mass/inertia, water, trim and full flight validation.
Neutral epochs cut drive while retaining coast/windmill loads; boarding/gangway/mooring
must use fresh completed shaft state. Spatial recovery alone initializes a new shaft
with the new body generation. Completed RPM/phase drives the hub; the tachometer
mesh remains INOP pending Blender/Unreal MCP authoring and visual verification.
Preserve required force-baseline revalidation and all existing campaign caps.
'''
s=s[:start]+new.replace('\n','\r\n')+s[end:];p.write_bytes(s.encode())
p=S/'docs/goals/GAME-PLAN.md'
replace(p,'As of 2026-09-06, this is an incomplete Unreal development build.','As of 2026-09-07, this is an incomplete Unreal development build.')
replace(p,'Moving rendered/stereo legibility, tracked grip/release, realistic solver-owned engine/RPM and finished cockpit','Moving rendered/stereo legibility, tracked grip/release, authored RPM needle and finished cockpit')
replace(p,'''The [powerplant preflight](../../../seaplane-vr-game/docs/vr/POWERPLANT_IMPLEMENTATION.md)
now binds the actual propeller position and quantifies missing thrust moments and
minimum power demand. Solver-owned start/stop, RPM, propeller load and reaction torque
still need implementation; the current animation proxy cannot satisfy realistic controls.''','''The [powerplant implementation](../../../seaplane-vr-game/docs/audits/2026-09-07-powerplant/README.md)
now provides solver-owned startup/run/coast, shaft RPM, blade-element loads, physical
thrust position/reaction and completed propeller animation. Native numerical,
component and free-body impulse tests support an explicitly estimated design.
Fresh shaft state now protects boarding/gangway/mooring, including stale-data refusal.
The tachometer remains INOP. This force-model change requires production mass/inertia,
trim, water and flight revalidation; the earlier isolated flight PASS is historical.''')
p=S/'docs/goals/GAME-RUNBOOK.md';s=read(p)
start=s.index('Powerplant preflight checkpoint (2026-09-06):');end=s.index('\r\n- A-L3:',start)
new='''Powerplant implementation checkpoint (2026-09-07): version1 estimated torque/inertia
and blade-element/momentum model now drives the production solver. Ordinary switch-off
and neutral epochs retain coast/windmill loads; spatial recovery creates a new stopped
shaft with the body generation. Completed shaft data drives the hub and protects
boarding/exit, gangway and mooring, including a producer-stall freshness check.
The audit at G/docs/audits/2026-09-07-powerplant retains three standalone probes,
three successful editor builds, focused native tests and broader editor regressions.
Fresh serial Unreal MCP confirms actual production design values and both complete
saved worlds/all1,079 Content unchanged. Runtime constants are estimated, not calibrated.

Next: actual moving rendered hub and authored tachometer (Blender MCP asset derivative,
Unreal MCP import/binding; preserve DATA validity and source pivots), then production
mass/COM/inertia, trim/water and the changed force model's required flight validation.
Make the engineering/pitch-balance consequences of the real1.95m thrust height explicit
before a populated departure. Do not repeat parked taxi, depth, water, foliage-detail
or old startup/gangway campaigns; do not silently reinterpret historical flight passes.
Keep all numerical faults/fuel interventions visible and outside accepted flight runs.
No current package, headset journey, stereo/AAA or90Hz result is implied.
'''
p.write_bytes((s[:start]+new.replace('\n','\r\n')+s[end:]).encode())
print('Updated product/runbook/runtime authorities and engineering model documentation')
