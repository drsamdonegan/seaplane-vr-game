# Stateful engine and propeller — 2026-09-07

The production Unreal physics path now simulates engine startup, shaft inertia,
propeller load and coast-down. Thrust acts at the authored propeller position;
mount reaction and rotor angular momentum contribute to the single aircraft wrench.
The visible hub consumes completed shaft phase/RPM. Boarding/exit, gangway and
mooring now require fresh, safe shaft state as well as neutral commands.

**This is an uncalibrated runtime candidate.** It does not establish a current
playable package, production flight envelope, AAA graphics or PSVR2 acceptance.
The tachometer mesh is still INOP. The new force model invalidates earlier flight
acceptance; the historical passing circuit remains useful evidence of the old model.

## Model and safety behavior

[Version1 design](../../vr/powerplant-v1.json) records units, estimates, measured
geometry, derivations and review bounds. The model uses450kW rated brake power,
1900 rated/600 idle RPM,12kg·m² shaft inertia and a2.4m two-blade fixed-pitch propeller.
These are fictional design estimates, not published S.21 performance. Eight radial
blade elements, approximate bounded polars and a uniform axial induced-velocity
solve calculate thrust/load. The energy and angular-momentum identities are checked.
See the [engineering contract](../../vr/POWERPLANT_IMPLEMENTATION.md) for limitations.

Off→Prime→Crank→Run is driven by actual shaft speed and elapsed solver time. Ordinary
switch-off and neutral command epochs cut drive while retaining shaft momentum and
passive thrust/drag. A reset acknowledgement no longer implies zero propeller force.
Spatial recovery remains an explicit new-body reset with a stopped shaft. No engine
code overwrites aircraft pose or velocity. Numerical faults reject the entire step
and log a powerplant status; fuel reduction and the non-reversing crank boundary are
reported. Neither is a silent successful-flight intervention.

Safe access requires RPM≤5, no active Prime/Crank/Run, neutral switch/throttle and
completed telemetry at the current solver clock. A native regression advances
physics while withholding publication: the retained zero-RPM record is refused,
then fresh publication restores eligibility. The old visual spool settings remain
serialized for compatibility but no longer drive or validate propeller presentation.

## Verified consequences

| Scope | Result |
|---|---|
| Standalone final MSVC probe |17,763 checks,0 failures; actual startup/idle/power/coast, adverse inflow, windmilling and atomic failure |
| Native FlightComponent |First PASS1.6431s; final freshness regression PASS1.6108s,0 test warnings/errors |
| Native AdapterExecution |PASS0.7099s; actual force integration and body pose at60/90/120Hz plus capped hitch and body recreation |
| Native TorqueComImpulse |PASS0.0308s; physical thrust/COM/reaction signs and SI conversion using actual mass/inertia |
| Editor/common suite |Both runs27/27 PASS; final owned PID15172/native0, exact inputs unchanged,0 test warnings/errors |
| Unreal MCP |Editor30272 reads actual production design; both complete saved worlds/all1,079 Content unchanged |
| Host design correspondence |All25 parameters agree with native readback;28 changed-value negative controls rejected |

The native schedules at60/90/180Hz converge near597.843RPM idle,1924.318RPM full
power and0.0423RPM after coast-down. At the first off step, RPM remains630.84–633.31
depending on the integration interval. At50m/s with the engine off, the standalone
shaft windmills at964.547RPM with negative thrust.

The actual native impulse fixture measures175.220RPM and61.659N thrust during
cranking. With live COM offset and a1.75m vertical arm, torque is107.903N·m about
physical+Y and283.328N·m about+X. Actual angular increments are+0.001245039rad/s
aboutY and+0.008292519rad/s aboutX, agreeing with measured inertia and the submitted
impulse. Thus elevated thrust pitches the nose down and the airframe reacts opposite
the physical−X rotor. This isolated test does not qualify production mass/inertia or trim.

MCP confirms the assigned DataAsset reads the new versioned defaults and measured
station(-1.05,0,1.95)m. No scene/asset mutation was needed. Production remains
`ff410933ff46e82279ddff1ed554f0033dd00a880684194b1fdbe0140ef64ceb`; the retained
gangway fixture remains `67342b71feaa9557113d0a28603160fb458f1e07ad24afbbf29a635be3b91a22`.
The editor ignored normal close; after a final clean inspection and PID/path/native
start-time checks, only that owned editor was terminated.

## Attempts, provenance and limits

Standalone probe1 failed its eight-second idle settling check at577.692RPM.
Probe2 extends the observation to12seconds without changing the target and records
interval-average applied loads for angular-momentum accounting. It passes. Probe3
uses physical−X rotation to match the authored leading edge and also passes; no
fourth standalone probe is required. Three editor builds succeed in147.04s,22.55s
and74.90s. Build2 adds native axis evidence and removes a new shadowing warning;
build3 adds the fresh-solver-clock access guard. Existing SetBase deprecation warnings
remain compiler diagnostics, separate from the zero-warning automation reports.

The first MCP inspection refused an already-existing run directory before mutation.
A fresh named inspection succeeds. The first documentation updater stopped on a
mixed-line-ending delimiter after writing its first two sections; the continuation
completes the remaining authorities. Host authoring errors are recorded separately
from native test failures. Source/control scripts and raw reports are retained.

Current compiled proof:
`1329f17f86c3701a2405d69432b60859153e2723769c6698eba3a05c730b1a98`.
The two earlier build proofs remain historical. MCP design/world readback predates
build3's runtime freshness-only change. The archive verifier checks payload bytes
on disk and in the actual Git index, including LFS objects when applicable.

The catalogue remains27 editor/common,3 legacy client and7 required rendered
identities. This checkpoint runs the27 editor/common identities; it does not claim
current all37 coverage. Historical client receipts are unverified for this source.
The adapter JSON retains some old spike/unsupported-sleep description text; the
separate FlightComponent test is the current sleep/wake evidence. No rendered test,
new package, physical Sense session, populated departure/return, moving stereo or
graphics/performance acceptance was run. The six unrelated tracked changes remain
untouched. All parked taxi/depth/water/foliage-detail/old startup and gangway caps remain.

Next: moving hub/tachometer presentation through Blender/Unreal MCP, then the changed
powerplant's production mass/COM/inertia, trim, water and flight validation. The large
new thrust-height pitch moment must be resolved through the engineering model before
claiming a populated departure. The goal remains active and incomplete.

The archive retains124 payloads/33,811,115bytes. Three host assembly errors are
retained: a compact receipt did not contain the assumed hash table; a native log
used a relative path; and resolving Saved followed its D: drive junction. The final
copy verifies the resolved native target while preserving its workspace-relative
archive name. These were bookkeeping corrections, with no further native build,
model test, visual candidate or gameplay campaign.
