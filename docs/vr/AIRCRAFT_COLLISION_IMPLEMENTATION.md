# Aircraft contact geometry

Unreal remains the only playable runtime. Blender authors assets. The island references
set style and rough shape; they do not set dimensions. This document specifies aircraft
contact geometry within the existing one-body Chaos integration.

## Contract

`USeaplaneAircraftBodyComponent` retains its component identity and legacy box fixture.
`USeaplaneAircraftDataAsset.PhysicsCollisionMesh` optionally supplies a hard reference to
cooked static-mesh convex geometry in aircraft-body centimetres. A null reference keeps
the existing fixture box. An explicit invalid reference fails configuration; it must not
silently substitute a box.

Configuration runs on the game thread before flight callback binding. The body must be
unwelded and unit scale. Accept only 1–48 convex solids, 4–128 finite vertices per solid,
identity element transforms, available Chaos convexes and `CTF_UseSimpleAsComplex`.
No mixed primitives, triangle-mesh simulation, second dynamic body or runtime decomposition.
The component uses the asset's existing BodySetup without rewriting its aggregate geometry.
The inherited box wireframe is suppressed for the compound; visible meshes remain separate.

The contact mesh does not supply displacement, pressure, aerodynamic coefficients, mass,
COM or inertia. The existing authored mass model must survive contact, engine mass updates
and body recreation. The callback retires before TermBody. The separate cockpit traversal
component stays QueryOnly, unwelded, and blocking Pawn/Camera; the force body ignores those
channels. Recovery clearance uses `ComponentOverlapMulti` with actual native geometry and
the body response table, so a wing obstruction cannot disappear outside the legacy box.

## Existing candidate and limitations

The source already contains 26 authored `UCX_SM_S21_CockpitTraversal_*` solids, imported as
`/Game/SeaplaneVR/Aircraft/Journey/Traversal_V1/SM_S21_CockpitTraversal`. The unchanged asset
SHA-256 is `4216b5fe5338da673535f86f2ad10b21596e32e80bf34523662eb0b68ce5ba13`.
On 2026-09-07 Blender MCP verified all source vertices against the pinned FBX expectations;
fresh Unreal MCP verified every native convex against its unique source counterpart within
0.005 cm. At the previous step-null settled pose, 135 sampled rays found contact-mesh gaps
of 1.133–11.657 cm beyond the boarding step. These are source measurements, not swept or
dynamic clearance approval.

This mesh was authored for traversal and contains coarse approximations and neutral control
surfaces. Internal decomposition cut faces make nearest-surface distances unsuitable as an
exterior-error acceptance metric. Propeller clearance retains its separate swept-disc
interlock. Reuse still requires native complete-volume step/wing checks, real impact,
mass/lifecycle tests and a changed-body production berth observation. Whole journey,
full route, compliant mooring, calibrated flight, packaging and PSVR2 performance remain open.

## Parked derivation

The separate new-convex generator is parked after three attempts. Attempt 1 failed its
face-enclosure check by 0.006365 cm. Attempt 2 required 70.149 cm numerical inflation and
correctly refused its 0.1 cm repair limit. Attempt 3's normalized support representation
enclosed the source but missed its 2 cm exterior fit at maximum split depth 6: the tail
section measured 2.472724 cm. No derived mesh, blend library or FBX was saved/imported.
The source remained clean and unchanged. Do not run a fourth attempt or widen those limits.
Auditing and integrating the previously authored mesh is a separate candidate, not a pass
of the parked generator's fit gate.

## Verification status

The production DataAsset now binds the 26-part compound, saved through Unreal MCP and
verified after an editor restart. Only that DataAsset changed among 1081 Content packages;
mass, forces, water geometry, visual meshes, traversal, maps and Blueprints are unchanged.
Its new SHA-256 is `1eb679788fcb52e5b8deaaf9993a81e9c7a0b26f4922c46824a1ded6371eea58`.

The first editor build failed on missing complete
`FOverlapResult` inclusion and the actors' base-typed body references. The narrow fixes
retain serialization types and explicitly access the managed component. Build 2 passed
in 71.19 seconds. Focused test 1 passed in 0.112683 seconds with zero test warnings/errors;
both broader runs passed all 27 tests, including the second run after the saved binding.
Compiled proof: `ac707a3b85d7b22c82f9d681ac3cd11506637e5c0734662c230c01dfdb13e697`.

The focused native `SeaplaneVR.Journey.MooringPolicy` test now includes the actual cooked
candidate, the complete measured step volume, a wing obstacle outside the old box, actual
Chaos shape count and contact impulses, rejected-asset preservation, and mass/recreation
checks. It confirms 26 actual native shapes on one Chaos actor, full measured step-volume
clearance, wing-obstacle blocking, one real nonzero collision impulse, and retained mass.

Fresh-editor production observation 1 collected 200 samples over 20.003557 simulated
seconds, with all dock collision enabled and zero contact notifications. The old box run
recorded 35. Final roll was -0.001792 degrees, pitch 4.892766 degrees and bow Z 59.273504 cm.
The body first slept at 0.911607 seconds. Mass/COM/principal frame/inertia readback stayed
within native tolerances throughout. StopPIE restored a clean 288-actor editor; all three
editors closed normally. Do not repeat the passing observation unchanged.

This resolves the measured false step-contact case. It does not accept dynamic bob,
compliant mooring or the walking route: transformed exit floors remain 154.558/158.826 cm
against the 120 cm dock top. Current editor tests pass, but three legacy client receipts,
seven rendered campaigns and the existing package are stale/unverified. See the
[retained audit](../audits/2026-09-07-aircraft-collision/README.md).
