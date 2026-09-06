# Aircraft mass and moment reference

Version 1 is applied to the production journey aircraft, 7 September 2026. It is
an estimated operating-weight model, with native mass/torque and lifecycle tests,
not a calibrated historical aircraft or a flight acceptance. See the
[audit](../audits/2026-09-07-aircraft-balance/README.md),
[derived values](aircraft-mass-v1.json) and
[weight assumptions](../../scripts/game/mass_properties/profile.json).

Latest retained rendered result: [keel-pressure flight audit](../audits/2026-09-07-keel-pressure/README.md).
The v5 water model takes off and completes a circuit; stable landing fails by the
170-second deadline and that campaign is parked3/3. The subsequent
[inertia-conditioning correction](../audits/2026-09-07-mooring-primitives/README.md)
passes native tests and live MCP readback but has no new rendered flight receipt.
The mass profile remains applied; full flight and populated-route acceptance stay open.

## Geometry and weight assumptions

Blender MCP measured the existing 86-object S.21 tachometer source without changing
or saving it. The 1,400 kg model includes 520 kg hull/equipment, 240 kg wing and
struts, 300 kg engine/pylon, 75 kg tail, 60 kg floats, 15 kg hub/propeller, a 90 kg
pilot and 100 kg fuel. These component weights and internal boxes are fictional
estimates. The operating weight stays fixed while on shore, boarded or flying;
there is no pilot-mass transfer, fuel burn or changing load distribution yet.

Named airframe meshes carry their assigned aggregate mass uniformly over triangle
area. Exact triangle first/second moments agree with independent degree-two
barycentric quadrature; a separate parallel-axis assembly agrees with the full
central tensor. Tessellation vertices do not receive equal masses. Internal pilot
and fuel masses use uniform boxes. Decorative, transparent-disc and collision
meshes contribute no duplicate mass.

The reviewed physics datum is source root Z=15.000000953674316 cm. Transform to body
metres, subtract that datum and reflect source Y once. This retains the existing
hull, panel, propeller, seat, gangway and collision coordinates.

| Quantity | Previous live collision box | Applied candidate |
|---|---:|---:|
| Mass, kg | 1,400 | 1,400 |
| COM X/Y/Z, body metres | 0 / 0 / 0 | 0.007243641 / 0.000000290 / 0.749754944 |
| Body Ixx, kg m2 | 396.666675 | 4425.004672 |
| Body Iyy, kg m2 | 8073.332800 | 4015.065699 |
| Body Izz, kg m2 | 8012.666400 | 6567.156550 |
| Body Ixz, kg m2 | 0 | 284.282089 |

Keep the complete tensor, including the small measured Ixy/Iyz products, in the
versioned JSON. Principal inertia and its quaternion preserve the full tensor;
principal entries are not the body-axis diagonal. The propeller's height above
COM is now about 1.200245 m, while its body-space station stays (-1.05, 0, 1.95) m.

## Runtime contract

`FSeaplaneMassProperties` is disabled for legacy/source-default fixtures. The actual
`DA_JourneyFixtureAircraft` enables version 1. Configuration requires a matching
positive reference mass, finite COM, positive principal inertia satisfying the
triangle inequalities, a unit quaternion, and an existing unwelded body at unit
scale. Invalid candidates refuse before native mutation.

`USeaplaneAircraftBodyComponent` writes native mass, principal inertia and local
mass pose under the physics write lock. Conversion occurs once: metres to
centimetres and kg m2 to kg cm2. Collision and component transforms are unchanged.
The full mass frame is reapplied after body creation and engine mass recalculation.
The body instance and native Chaos inertia-conditioning flag are explicitly disabled.
Readback checks both flags as well as mass/COM/tensor; a deliberately conditioned
negative control is refused. Reconfiguration and recreation retain the correction.
The current fixed dock fixture still conditions its joint and locks all six axes;
the replacement compliant primitives disable joint conditioning and projection,
but are not yet integrated into production boarding, mooring or recovery.
Flight callbacks retire on mass changes, then require a new generation and a
completed neutral acknowledgement. Spatial recovery follows the same lifecycle.
Disabling the profile restores engine-computed collision mass properties.

`GetNativeMassProperties` reads the native mass frame and principal tensor. Unreal
5.8.2 `UPrimitiveComponent::ScaleByMomentOfInertia` rotates only by the component
frame, ignoring rotation of mass; do not use it as the full world tensor for this
profile. Reconstruct the world tensor from the native mass quaternion and body
rotation. Native impulses in three rotated poses independently verify the result.
Unreal Python's positional `Quat(...)` construction narrowed values to float;
the MCP authoring recipe writes reflected double fields and checks exact readback.

Aerodynamic coefficient moments are about `AeroMomentReferenceM`, explicitly the
old body datum (0,0,0). After coefficient sign conversion, the kernel adds
`(aero reference - live COM) cross aerodynamic force`. Propeller position/reaction/
gyroscopic terms and water panel arms retain their own single physical cross
products. Do not shift thrust or hydro forces through the aero term again.
[NASA's moment-balance description](https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/trimmed-aircraft/)
explains why trim must balance moments about the centre of gravity.

## Equilibrium and remaining acceptance

The compiled worksheet uses the actual production kernel, powerplant and fresh
native DataAsset/mass observations. Independent level-flight force/moment equations
agree within 0.02 N/Nm, using all three controls and the full inverse inertia.
The shaft solve uses the actual powerplant equations; it does not replace them
with a different thrust curve.

| Speed | Required elevator | Existing trim covers it |
|---|---:|---|
| 30 m/s | 12.872 degrees | No; stick input required |
| 35 m/s | 9.723 degrees | No; stick input required |
| 40 m/s | 7.511 degrees | No; stick input required |
| 45 m/s | 5.912 degrees | No; stick input required |
| 50 m/s | 4.724 degrees | Yes |
| 60 m/s | 3.123 degrees | Yes |

The existing +/-5-degree trim limit remains unchanged. All 12 balanced sampled
speeds (30-85 m/s) stay within full control deflection and avoid fuel-cut
intervention. 28 m/s has no attached-lift equilibrium; 90/95/100 m/s have insufficient
level-flight power in this model. These steady states do not prove stall recovery,
transient stability, comfortable control response, water stability or a flown
route. Neutral pitch acceleration is around -50 degrees/s2 at 40 m/s; the new roll
response is slower, while pitch inertia is lower. Validate the actual changed
force model dynamically before accepting takeoff, circuit, landing or return.

The next independent flight work uses the current production mass profile and
powerplant, then the populated departure/return route. Historical box-mass flight
passes cannot accept this revision. Existing parked taxi/depth/water/art/startup
caps remain binding. Full PSVR2 controls, native90Hz, current packaging and AAA
visual approval are still required.
