# Journey aircraft presentation candidate — 2026-09-05

Source-only opt-in `USeaplaneAircraftPresentationComponent` for the recovered L1
`ASeaplaneJourneyAircraft` Blueprint. It does not alter the diagnostic pawn, plant,
router, body, collision, input anchors, materials, or canonical acceptance harness.
Build and actual component/visual acceptance remain pending integration.

## Integration

1. Integrate the compiled B Journey/FlightModel APIs (completed publication from
   `1cdb36c` onward), then these three new runtime files and the focused test file.
   R's older FlightModel is deliberately not edited or used to claim compatibility.
2. Build `SeaplaneVREditor` for UE5.8.2, CL56702186. Run the exact native test
   `SeaplaneVR.Journey.PresentationMath`; it uses Unreal's actual quaternion methods
   for the surface direction/pivot tests. It is a new focused identity, not silently
   added to the canonical exact coverage inventory.
3. Through Unreal MCP, add exactly one component of this class to root's
   `BP_S21_Journey` visual recipe (`c1d976f`), compile/save/reopen. The component
   discovers `seaplane-part:<ModelName>` tags for AileronL/R, Elevator, Rudder,
   Stick, Throttle, PropHub and PropDisc. Each must be unique, registered, Movable,
   unit scale, NoCollision, no simulation/auto-weld, and have a mesh. All animated
   parts attach to PhysicsBody; PropDisc attaches only to PropHub. Missing/ambiguous
   or invalid parts disable presentation with `SEAPLANE_PRESENTATION_FAILED`.
4. Match StickTravelCm=12 and ThrottleTravelCm=18 to the Explorer defaults. Review
   full travel against the cockpit and tracked grip reach. The model Stick base
   marker is not automatically the user's hand contact point; author input anchors
   separately. No force, collision or control callback comes from this component.
5. In an actual client Journey fixture, confirm READY and take rest/positive/negative
   pitch, roll, yaw and throttle observations. Inspect both external and seated
   views; verify only seven component transforms change and PropDisc remains hidden.
   Check pause holds orientation, neutral input reset, body recreation, duplicate
   completed frames, and that invalidating a visual's collision/parent disables
   presentation without moving the invalid component. Build/focused tests and these
   runtime checks are still required; no engine was launched for this preparation.

## Axis and pivot evidence

The protected Blender recovery source is A commit `12234a1`, FBX SHA256
`5f23a659f5fc6727c83fbb3a16496a31d657ae83c444fdc12d2b999d04d04db7`,
source signatures `f70e741e75d6c1a528dcd6ade85a4e88b9e1a100de0a2e29d29797d30cd27364`.
The profile uses source centimetres `(x,y,z)` to Unreal `(x,-y,z)` exactly once;
presentation performs no additional handedness conversion. Source rotations are
zero and scales one. Actual Interchange source verification remains the importer's
responsibility before the Blueprint can be accepted.

All control-surface trailing edges lie at local X<0 and origins sit on their hinges.
Positive nose-up raises elevator trailing edge (local +Y axis-angle); positive roll
right lowers left aileron (-Y axis-angle) and raises right aileron (+Y); positive
yaw right moves rudder trailing edge towards Unreal +Y (-Z axis-angle). These are
geometric directions, not additional forces. Angle magnitude reads the active
Data.MaxControlDeflectionDeg (20° default). UE `Math/Rotator.h` documents pitch and
roll axis-angle inversion, so Euler labels are not used to guess a sign.

Stick's 45cm shaft is centred at saved origin `(130,0,52.4999962)`cm, with its base
at `(130,0,30)`cm. Default local base `(0,0,-22.5)` differs only by source rounding.
The full handle travel is -X12cm for pullback, +Y12cm for roll right, matching the
Explorer's actual local grip equations. A quaternion tilts about the fixed base,
preserving shaft length and authored rest pose. Throttle has no source hinge; its
15x4x10cm box follows the existing +X18cm slider input, from its authored rest.

PropHub contains the two solid blades and hub and spins around local X. In
`A/scripts/aircraft/l1_propeller.py`, the positive source-Y blade's leading edge is
positive Z; positive source-X angular velocity moves towards that edge. Reflecting
source Y reverses the axial pseudovector, giving negative Unreal X axis-angle.
PropDisc retains local translation `(-10,0,0)`cm and inherits its parent's rotation
once. Rest transforms are cached once and every pose is composed from them, so
repeated deflection cannot accumulate translation/rotation drift.

## Clock and RPM limits

The component ticks after Journey's completed-physics publication. It requires
fault-free scene/post-integration attestation and matching nonzero generation,
epoch, latest sequence and completed timestamp. Duplicate publication holds the
pose. Invalid/not-ready publication restores neutral visual controls and suspends
the rotor. Re-arming establishes a new visual clock baseline; engine pause creates
no game-time catch-up. It reads the latest existing router only on a fresh completed
frame: surface/handle positions display commanded controls, not a new actuator or
an assertion of exactly which input the completed solver step consumed.

`VisualRpm` is explicitly a presentation-only proxy. The current plant reports
thrust, not engine RPM. Completed thrust divided by the existing speed-adjusted
maximum estimates consumed throttle; current engine state gates a visual target
between 30% idle and Data.PropRpmMax. Exponential spool constants are .35s up/.8s
down, integrated with completed physics time. Exact exponential angle integration
avoids frame-subdivision drift for a constant target. It cannot satisfy an RPM,
engine calibration, propeller performance or flight-model gate.

The solid prop remains visible and may alias at high RPM in VR. PropDisc remains
hidden; no reviewed blur material has been supplied. Blade blur, audio, actual
shaft RPM, switch/gauge animation, cockpit clearance, human Sense interaction and
AAA visual acceptance remain separate work. No material or asset changes occur here.
