# Mooring component candidate and actual berth observation

7 September 2026. The queued flight-component candidate is **PARKED at 3/3**.
Its source is retained here, but the active native source has been restored exactly
to `e07d37b9`. The restored build passes all27 editor tests, with zero warnings or
errors and unchanged inputs. Production still uses the rigid dock fixture.

The independent Unreal MCP observation establishes a different released berth pose.
It does not enable compliant mooring or authorize boarding at that pose.

## Candidate outcome

The candidate adds weak requester ownership, neutral semantic ingress, completed
PostPhysics validation, a second validation and scene operation at the following
PrePhysics boundary, and completion after the resulting neutral solve. It also
includes cancellation and uncertain-scene outcomes. The candidate test uses one
actual `UWorld::Tick` per engine frame, without manually calling flight pre/post
ticks, advancing the scene or changing `GFrameCounter`.

| Attempt | Build | Native focused outcome |
|---|---:|---|
| 1 | PASS98.30s | FAIL: fixture instantiated abstract `UActorComponent`; no transition proof |
| 2 | PASS7.08s | FAIL: first capture completion assertion; cleanup also warned about missing EndPlay |
| 3 | PASS7.92s | FAIL: diagnostic split isolates exact-zero force/trim assertion; zero test warnings |

Attempt3's first capture passes actual PostPhysics/next-frame PrePhysics ordering,
both validations, one native joint activation, fresh resulting solver output,
current pose, ready controls and a neutral router. Its combined predicate
`EngineTorqueNm==0 && ThrustN==0 && PitchTrim==0` fails. The retained diagnostic
rounds all three values to twelve decimal places and displays zeros; it does not
identify which tiny residual failed equality. Passive propeller/aero forces remain
active under neutral input by contract. That is a possible explanation, **not a
verified diagnosis or permission to relax an acceptance test**.

The test stops at that failure. Its intended100 capture/release pairs and lifecycle
cases did **not** run to completion. Do not cite the earlier adapter100 tokens or
mechanical100 pairs as this test's result. No fourth candidate attempt was made.
Next work pass must retain individual scalar values at sufficient precision and
check neutral commands separately from physically valid passive loads.

Candidate3 and its earlier executed versions are under
`raw/gates/p3-mooring-component/`. The three original native reports/logs and build
input/provenance files are retained. Restoration build PASS39.79s; restored broad
PID5304/native0,27/27 clean. Current compiled proof:
`a3e6c283733959c5377894456514d89da9dc3d165ae62440302cb9dfbdf3f0d0`.
Restoration is baseline verification, not a fourth candidate pass.

## Stationary production observation

Fresh editor6640: serial MCP list/describe, clean production inspection, SIE,
native balance inspection, then `probe_settled_berth` attempt1. It releases only
the transient six-axis fixture and wakes the body. No controls, body pose,
mass/tuning, collision responses or saved assets are changed. The existing dock
and gangway collision remain active. The callback records200 samples over
20.004279 solved seconds and then unregisters itself.

| Measurement | Held fixture | Released observation |
|---|---:|---:|
| Body origin Z | 11.667001cm | 20.971063cm |
| Bow socket Z | 16.667000cm | 59.392338cm |
| Pitch | 0° | 4.918795° nose-up |
| Roll | 0° | 0.702050° |
| Buoyancy | 20,011.594N | 13,864.835N |

Body displacement is(+0.824782,+6.167644,+9.304062)cm; bow displacement is
(+0.857517,+4.302678,+42.725338)cm. Maximum sampled speed is25.023707cm/s.
The final4.983434 seconds contain zero reported linear/angular velocity and zero
position range. Native mass remains1,400kg with inertia conditioning disabled;
engine torque/RPM stay zero and no clamped water panels are accepted by the probe.

This is a candidate resting pose in the populated berth. Sleep/contact state was
not instrumented, so it is not proof of a free hydrostatic equilibrium, ten-minute
buoyant bob, force balance, gangway sweep clearance, reachable exit or safe capture.
The sizeable bow-height change must inform the new anchor and boarding geometry.
No geometry correction or new anchor has been authored yet.

StopPIE discards the release. The saved-data audit verifies all three worlds and
all1,081 Content packages unchanged against the keel-pressure baseline; the shared
aircraft asset remains `8256bc40…`. Final inspection is clean. The owned editor
ignores its normal close request and is terminated only after PID/start/binary and
clean-receipt verification; no native owner remains. No Blender edit was needed.

## Evidence and next work

`payloads.json` binds69 retained payloads/31,923,227 bytes, including native results,
candidate source, current restored source, MCP scripts, all200 samples and full
saved-world observations. `verification.json` records actual Git-index verification.
The six unrelated tracked modifications remain unchanged.

Keep the component candidate parked for this pass and preserve every earlier
flight/taxi/startup/gangway/art cap. Next independent J work is a current Development
package of the restored runtime and strict cook verification, followed by the pass
audit; no parked startup retry. Next work pass resumes the diagnosed component,
zone/one compliant joint, player fade, settled clearance and recovery integration.
Full populated return, physical Sense, AAA/moving stereo and native90Hz remain open.
