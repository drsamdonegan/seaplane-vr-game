# Dynamic water station datum correction

Hydrodynamics v4 now places all ten dynamic water stations at the measured body-space
keel. The previous stations retained the source origin,0.150000009537m too high.
Unreal MCP saves only those ten Z coordinates. Closed-volume buoyancy, all other
aircraft properties, all three worlds and other1080 Content packages remain unchanged.
**Powered takeoff and the full PSVR2/AAA goal remain unproven.**

The source datum comes from the existing Blender MCP-derived aircraft profile. Independent
vertical intersections with the full-detail hull/float meshes agree within5.1micrometres
after subtracting that datum. Reflected double vector fields preserve the exact translation.
No geometry or visual asset was reauthored.

MCP35072 PREFLIGHT/APPLY1 saves the shared DataAsset; fresh7412 AUDIT1 verifies readback
and the complete protected-world/Content comparisons. SHA changesa313f14b to
`fe0b9cda3532c10918ce75a9d5e33e935685327a53b62a4f7ed9e79d036d365f`.
The first editor requires verified clean owned termination after normal close is ignored;
the second closes normally. Neither remains live.

The focused native regression evaluates the actual saved data at a prescribed shallow
draft,4degrees nose-up and20m/s. Corrected probes produce10530.48N planing support; the
old-datum null produces0N at the same pose. Closed-volume buoyancy is identical485.35N,
and neither endpoint clamps. This is a force/contact check, not a takeoff trajectory.

Editor build1 PASS7.92s. Focused FlightComponent1 PASS1.640s with zero test warnings/errors;
an external HTTP timeout appears after queue completion. Broad PID28708 exits0 with
27 successful assertions:26 clean and one AdapterExecution success containing the same
3-second external connectivity warning. Inputs remain unchanged. Do not report a
warning-free broad run. Current compiled proof:
`f1f07f79b8911a44cb32fc8c6615960ae246c5c19c0fa9172d3590ca5f15a9b3`.

The stationary native force study uses a fresh MCP read of the saved v4 design, the
production kernel/powerplant/geometry code, steady shaft state and prescribed airspeeds.
It searches heave/pitch from three initial attitudes at25/50/100% throttle, including
the retired datum as a null. Study1 retains20 completed rows, then stops on a clamped
high-immersion search guess. One exact diagnostic confirms native return0 and one
clamped panel. Study2 resumes those20 rows without reevaluation, permits clamped search
guesses, records their occurrence and rejects clamped endpoints for eligibility.
All144 rows complete;97 converge and no endpoint clamps. Nonconverged rows cannot
establish a physical state. This scope has used2/3 invocations; no unchanged third run.

At full power, the converged v4 branch remains nose-down: -1.03degrees at rest,
-3.51degrees at10m/s, -5.77degrees at15m/s and-8.71degrees at20m/s. Net forward force
is+668N at15m/s and-4222N at20m/s, with zero planing support on this negative-pitch
branch. These stationary observations provide no successful acceleration or flight proof.

![Inspected datum and branch plot](raw/gates/p3-panel-datum/panel-datum.png)

A new read-only survey exposes the next model assumption: the production kernel applies
the same body-up pressure normal at every panel, although the measured forebody keel
slopes are0,4.45,12.38 and25.29degrees. Three ray spacings confirm the longitudinal
slopes. Intersected triangle normals are also retained; their transverse components
must not be blindly assigned to a strip representing both sides of the keel.
The plotted slope arrows are measured and **unapplied**. Next: implement/validate
pressure direction and incidence from the measured local longitudinal keel tangent,
with explicit treatment of the symmetric strip assumption, then reassess powered
pitch and an ordinary-input takeoff procedure. No unsupported elevator propwash or
control-limit expansion is authorized by this evidence.

Flight remains`p3-mass-flight`2/3; the third attempt is reserved. All7 selected rendered
campaigns remain historical/unverified against the changed model/data. Preserve every
parked taxi, depth, water-art, foliage-detail and old startup/gangway cap. There is no new
package, populated return, actual Sense, moving stereo, AAA or full-route90Hz acceptance.

The [Content baseline](baseline.json) advances explicitly; all map/world baselines remain
the tachometer audit. [Payloads](payloads.json) bind native/MCP reports, both stationary
attempts, exact executed scripts, saved backup, measured slopes and inspected plot.
Rebuildable binaries and duplicated report web UI are omitted; compiler inputs and
binary hashes remain. Six unrelated tracked modifications are preserved.
