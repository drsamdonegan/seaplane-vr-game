# Aircraft mass and balance — 7 September 2026

The production Unreal aircraft now uses a Blender-derived estimated mass
distribution, including its full rotated inertia tensor and centre of mass.
Aerodynamic moments are explicitly transferred from their fixed reference to the
live COM. Native tests and a fresh production simulation verify the implementation.
This is an engineering improvement; the game, full flight/return, reference visual
quality, current package, PSVR2 controls and native90Hz remain unaccepted.

[Model and runtime contract](../../vr/AIRCRAFT_MASS_PROPERTIES.md) ·
[Derived parameters](../../vr/aircraft-mass-v1.json) ·
[Saved Content baseline](baseline.json) · [Raw inventory](manifest.json)

## Findings and implementation

The initial production SIE observation (editor2872) had1,400kg at the collision-box
origin and inertia(396.666675,8073.332800,8012.666400)kg m2. Its uniform-box identity
was verified. The first compiled equilibrium worksheet found9.838degrees of
elevator at40m/s against only5degrees available trim.

Blender MCP28388 measured the existing clean86-object source491bf412 without an
asset mutation. Estimated component weights integrate to1,400kg, COM body
(0.007243641,0.000000290,0.749754944)m and a non-diagonal inertia tensor. The full
derivation retains triangle geometry, per-part weight/centroid/inertia, independent
quadrature/parallel-axis checks and explicit uncalibrated assumptions.

The managed body applies native mass, principal inertia and local mass pose;
recreation and engine mass recalculation preserve them. Flight configuration and
recovery retire the callback and require a new neutral generation. The kernel
adds the separate aerodynamic-reference cross product after coefficient sign
mapping, preserving the existing propulsion and hydrostatic owners.

Unreal MCP19832 inspected all three complete journey worlds and the actual shared
DataAsset, then saved the profile. Fresh editor38420 verifies exact reflected
values, unchanged complete worlds and all1,081 Content packages. Only
`SeaplaneVR/Fixtures/Journey/DA_JourneyFixtureAircraft.uasset` changes:
`d4530e1e...` → `5451ed0825be6662cbfca45fac879c6f86c750405d315614a3d29be93d2075ef`.
Production11301bda, gangwaya4cfe514 and recovery5c6bb6ec maps are unchanged.
Fresh SIE confirms native mass1,400kg, COM and full principal frame, completed
neutral physics and no motion at the existing moored pose. This is not a boarding
or flight observation.

## Verification and retained failures

- Blender derivation1 failed quaternion reconstruction using float mathutils;
  derivation2 passed with double precision. The .001kg m2 limit was retained;
  final reconstruction error1.443e-12kg m2 and quadrature error3.553e-15m2.
- Editor build1 failed after92.21s: missing DataAsset include and two shadowed test
  variable names. Narrow repairs made build2 pass in19.54s; proof
  `4a3393162921535cc734fa702e3f871f829ad4cb194b44f0bb1b27454968ac60`.
- Native TorqueComImpulse1 PASS0.034876s: full candidate tensor/COM, three rotated
  native impulses, wrong-principal-frame negative controls, invalid input refusals,
  recreation, recalculation and restoration of default mass. Existing water and
  elevated-engine impulse checks still pass. The new INFO vectors print rounded
  values; the native assertions use1e-6cm/s and1e-7rad/s tolerances.
- Native FlightComponent1 PASS1.630567s: aerodynamic-reference force/moment identities,
  actual configure/recreate/recalculate/spatial-recovery/neutral acknowledgement,
  plus existing powerplant, control and recovery tests.
- Asset APPLY1 saved then failed exact readback because Python's positional Quat
  constructor narrowed to float. APPLY2 writes reflected double fields; exact
  comparison passes. Both the failed saved asset and corrected recipe are retained.
- Fresh asset AUDIT1 and native mass observation2 PASS. Unreal's component inertia
  helper omits mass-frame rotation; the audit retains it as a negative diagnostic
  and uses the native mass frame to reconstruct the actual tensor.
- Worksheet1 failed host path handling before compilation. Worksheet2 passed the
  original-box analysis. Worksheet3 passes the changed-mass analysis:12 balanced
  samples,5 outside current trim,3 without power and1 without attached lift.
  Maximum force/torque residuals0.001096N/0.000567Nm. No fourth worksheet invocation.
- Broader editor suite27/27 PASS, zero test warnings/errors, native24260 exit0,
  inputs unchanged. This is not all37 required identities or current rendered
  campaign coverage. The current build provenance validates after these checks.

All three owned Unreal editors and Blender exited after clean inspections; normal
close was ignored where recorded, followed by verified owned termination. Editor3
closed normally. Six unrelated tracked modifications remain byte-identical and
unstaged. No new package, rendered flight, screenshot, physical Sense or visual
acceptance was attempted here.

At50m/s the new calculation requires4.724degrees elevator, within current trim;
40m/s still requires7.511degrees and manual stick pressure. Trim remains unchanged.
Equilibrium is not dynamic stability: native controlled flight with this exact
profile/powerplant and then the populated route remain the next work. Raised COM
also requires water/roll stability validation. Historical flight evidence predates
this mass/force baseline. Preserve all parked taxi, depth, water, foliage and old
startup/gangway caps.

The archive retains187 payloads (110,934,164 bytes); every payload matches disk and
the actual Git index or LFS object. The28 active byte-bound code/recipe/asset paths
match their staged bytes. Compiled runtime and asset bytes are unchanged; one
Python trailing space was removed after execution, whose exact recipe is retained. Narrow attributes retain their original
line endings; no native input changed during staging. See [verification](verification.json).
