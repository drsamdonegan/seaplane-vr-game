from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];S=ROOT.parent/'Seaplanes'
def read(p):return p.read_bytes().decode('utf-8')
def replace(p,old,new):
 s=read(p)
 if old.replace('\n','\r\n') in s:old=old.replace('\n','\r\n');new=new.replace('\n','\r\n')
 assert s.count(old)==1,(str(p),old[:75],s.count(old))
 p.write_bytes(s.replace(old,new).encode('utf-8'))
p=ROOT/'docs/PSVR2_UNREAL_IMPLEMENTATION_PLAN.md';s=read(p)
start=s.index('Implementation preflight: [stateful powerplant migration]');end=s.index('Implement:',start)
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
start=s.index('Powerplant preflight checkpoint (2026-09-06):');end=s.index('- A-L3:',start)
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
