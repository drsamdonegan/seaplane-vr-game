# Closed hull buoyancy

Hydrodynamics v3 replaces effective point displacement with the enclosed, submerged
volume and centre of buoyancy of the Blender hull and two floats. Unreal remains the
only runtime. This corrects a measured geometric mismatch; powered takeoff, calibration,
the populated route and PSVR2 acceptance remain open.

The saved shared aircraft DataAsset uses geometry version1,447 vertices and882 outward
triangles. The canonical boundary is `artifacts/aircraft/hydrostatics-v1/geometry.json`,
SHA `fdb6650700d3fc6bbedc3daba95d1adae1925c91f57ddc7c90f1444caa9a4a8c`.
The separate Blender library preserves its reduction setup. The original86-object
aircraft source491bf412 is unchanged. Subtract its15.000000954cm physics datum, convert
to metres, reflect Y once and reverse triangle winding. Runtime positions use float32.

| Boundary | Full-detail volume,m3 | Runtime volume,m3 |
|---|---:|---:|
| Hull | 5.493131935 | 5.480432228 |
| Left float | 0.159983754 | 0.158095479 |
| Right float | 0.159983754 | 0.158095508 |

`CopyTuningOnGameThread` rejects unsupported versions, excess capacity, nonfinite
vertices, invalid indices, open/inconsistent edges and inward connected volumes before
publishing an immutable POD. The fixed capacities are512 vertices and1024 triangles.
Topology is checked at publication; callback validation checks counts, indices and
finite values. The physics callback allocates no heap memory and reads no UObject.

At the solver timestamp, clip the closed boundary against the existing horizontal
flat-water plane. Signed tetrahedra give displaced volume and first moment. Integration
uses local XY and an origin on the cut plane, so the closing cap contributes zero;
fully immersed bodies use the body origin to avoid large-depth cancellation. The
resulting centre rotates with the body and applies `rho * 9.81 * volume` once about
the live COM. Disabled water supplies no water force. Version0 retains historical
panel displacement for old diagnostic fixtures.

The existing pressure, skin/form drag and damping equations retain their own ownership.
In version1, each panel contributes only its bounded dynamic normal term:
`max(0, legacy_buoyancy + damping) - legacy_buoyancy`. Its hydrostatic term is zero.
The volume force is added once after panel accumulation. Pressure clamping remains
reported. `WetProbes` retains dynamic contact counts, with one volume-contact fallback
when geometry is immersed between otherwise dry probes; this prevents false dry-flight
reporting. The legacy immediate flight path refuses geometry-enabled aircraft.

Validation:384 compact/full-detail comparisons,384 independent/native clipping comparisons,
analytic partial/full/inverted/translated boxes, invalid-geometry controls, single force/COM
ownership and a real Chaos impulse. Maximum compact/full-detail centre error7.43mm;
maximum moment error178.99Nm. Native/independent clipping error below2.58e-14 in the
recorded values. The native impulse differs from start-force prediction by0.0196%,
including the small change in immersion during integration. A host callback benchmark
including ctypes averages14.3–21.7microseconds; this is not full-game90Hz acceptance.

All27 editor/common tests pass with zero test warnings/errors. See the
[retained audit](../audits/2026-09-07-hull-hydrostatics/README.md) for exact sources,
attempts, save/reload evidence and remaining limits. No current flight campaign or
package is accepted by these component tests.

Hydrodynamics v4 now corrects the separately measured0.15m dynamic-station datum error.
Only ten panel Z coordinates change; v3 closed geometry and force ownership remain.
See the [datum audit](../audits/2026-09-07-panel-datum/README.md) and
[v4 profile](hydrodynamics-v4.json). Actual saved-data native contact checks pass, but
the stationary v4 full-power branch remains nose-down. [Local keel pressure](KEEL_PRESSURE.md)
is now implemented and saved as v5: measured longitudinal strip normals replace body-up
pressure direction/incidence, while all closed buoyancy and v4 contact positions remain.
Native analytic/passivity controls and fresh MCP readback pass. A stationary accelerating
low-pitch branch exists through35m/s. Rendered cycle3 now proves isolated takeoff and
a full circuit, but fails the stable landing deadline. Its3/3 cap remains binding;
populated flight/return and headset acceptance are still open.
