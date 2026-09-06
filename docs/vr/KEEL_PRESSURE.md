# Local keel pressure — hydrodynamics v5

The saved aircraft now uses measured longitudinal keel normals for dynamic planing
pressure. Unreal remains the only runtime. This corrects the uniform body-up normal
that ignored the curved bow. It does not establish successful flight or AAA/PSVR2 acceptance.

`hydrodynamics-v5.json` derives ten normals from the retained Blender MCP survey of
the unchanged aircraft source `491bf412…`. Vertical ray pairs at 1, 2 and 4 cm spacing
agree within 1e-5 in slope. Forebody slopes are 0, 4.45, 12.38 and 25.29 degrees;
float slopes are about 0.26 degrees. Each existing panel represents a symmetric
cross-section strip, so its effective transverse normal is zero. One-sided triangle
normals at the keel edge would incorrectly create a lateral force for the whole strip.
This remains a strip approximation; three-dimensional wetted pressure and deadrise
effects have not been calibrated.

The DataAsset's `PlaningNormalBody` is copied on the game thread into the immutable
panel snapshot. It must be finite, unit length, have zero body Y and positive body Z.
Default `(0,0,1)` retains the previous pressure model for old assets and diagnostic
fixtures. The legacy immediate flight path refuses an authored nonflat normal.

For normal `N=(Nx,0,Nz)`, the local forward tangent is `T=(Nz,0,-Nx)`. Rotate both with
the aircraft. At the panel, resolve water-relative velocity along T and inward against N.
Only forward, incoming flow on an upward-facing eligible wet panel produces pressure:

`P = 0.5 * water_density * forward_speed^2 * wetted_area * Cp(incidence)`

The force is `P*N`; its moment uses the panel's actual arm about the live COM. Incidence
is `atan2(incoming_speed, forward_speed)`. Consequently pressure work against the
water-relative point velocity is nonpositive. Existing contact, curve and clamp
diagnostics remain. Closed-volume buoyancy, dynamic vertical damping, form/skin/lateral
drag, all v4 station positions, mass, powerplant, aircraft controls and pilot are unchanged.

The focused native FlightComponent test passed in 1.621552 s with zero test warnings
or errors. It covers independent 10-degree pressure/torque arithmetic, rotational and
common water/body velocity invariance, default-flat and separating/reverse/tangent-flow
controls, invalid normals and 81 varied-motion passivity cases (55 produce pressure).
The analytic 10 m/s, 1 m2 strip produces 5334.154707 N of normal pressure. Existing
closed buoyancy and real Chaos impulse checks also pass.

Unreal MCP PREFLIGHT/APPLY1 and a separate fresh AUDIT1 verify the saved shared
DataAsset `8256bc40f77351a2515afc804177545d5440a7eb7ad163e49d35fcf761fb2611`.
All three worlds and the other 1,080 content packages are unchanged. Build 2 passes
with current saved inputs; all 27 broad assertions succeed, with one AdapterExecution
warning from an external HTTP timeout. This is not a warning-free broad run.

The bounded stationary study evaluates the production kernel and steady shaft solver
against the fresh saved readback. A flat-normal null reproduces all 17 outputs in 24
retained v4 states exactly. The changed model produces 18 converged, unclamped endpoints
from 24 searches. Failed searches are retained and are not accepted as equilibria.

| Speed, m/s | Low-pitch branch, degrees | Net forward force, N | Planing pressure magnitude, N |
|---:|---:|---:|---:|
| 0 | -1.029 | 7444 | 0 |
| 5 | 0.410 | 6054 | 2496 |
| 10 | 2.005 | 4513 | 8317 |
| 15 | 1.928 | 4359 | 11219 |
| 20 | 1.742 | 4034 | 11333 |
| 25 | 1.534 | 3685 | 10905 |
| 30 | 1.370 | 3316 | 10198 |
| 35 | 1.249 | 2930 | 9291 |

These are prescribed-speed, full-power/full-elevator heave/pitch equilibria, not a
trajectory or stability proof. Other converged deep nose-down branches remain at
30–35 m/s.

The actual rendered campaign's third attempt now takes off and reaches 40 m/s plus
100 m by 45.065 s. It completes a 360-degree circuit and cuts the engine at 122.882 s.
Peak airspeed is 52.817 m/s and reported peak altitude 124.742 m. All observed forces
remain unclamped; no nonfinite state or engine limit intervention is reported.

The whole test **fails** its stable landing condition at 170.001 s. The first returning
wet sample occurs at 169.986 s, leaving about 0.014 s of observed wet contact instead
of the required two seconds. Final speed is 31.691 m/s, vertical speed -1.041 m/s,
pitch 9.801 degrees and roll 0.101 degrees. No post-deadline rollout was simulated.
The native result's free-form failure string is empty; its Automation error explicitly
identifies the stable-wet-contact assertion. This is a failed landing proof, not a crash.

Campaign `p3-mass-flight` is now parked3/3. Do not run a fourth attempt, rename it to
evade the cap, or extend the deadline. Retain this takeoff/circuit evidence and carry
the approach/flare timing diagnosis into the next work pass after independent work.
The isolated feedback-pilot test does not prove the populated lagoon, user flight,
return/mooring/exit, current package, Sense operation, AAA visuals or native 90 Hz.
See the [retained audit](../audits/2026-09-07-keel-pressure/README.md).
