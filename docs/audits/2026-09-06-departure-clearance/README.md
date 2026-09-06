# Departure collision survey — 6 September 2026

The native Unreal runway sweeps found no blockers. The complete depth survey did
not pass. This checkpoint does not establish taxi, flight, a playable return loop,
PSVR2 controls, or AAA visual quality.

The saved source describes a 900 m by 30 m runway with a required 6 m water depth.
The aircraft berth is approximately 87 m to the side of its centreline, so runway
clearance alone cannot establish the taxi connection.

Unreal MCP queried the unchanged populated `L_IslandJourney_V1` map using the
native `PhysicsActor` profile and actual saved aircraft dimensions. Four straight
900 m box sweeps were clear: the hull, full aircraft mesh bounds at the centre,
and those bounds at both allowable lateral edges. Bounds include the nested
propeller disc through its actual world transform. These are fixed-orientation
geometric envelopes; no aircraft was moved or rotated.

A separate box sweep detected the exact saved dock ramp collider. This negative
control demonstrates that the query can detect an existing collision body.

Of 111 downward rays across the centre and both runway edges:

- 81 hit a bed, at depths from 7.2896 m to 19.9196 m.
- 30 had no hit within the 20 m query length.
- None returned an obstruction shallower than the required 6 m.

The survey required every ray to identify a bed, so its native result remains
**FAIL**. A ray with no hit cannot distinguish a deeper bed from missing collision.
The 20 m ray length is a diagnostic limit, not the game's maximum permitted water
depth. `observation-summary.json` retains that distinction and does not relabel
the native failure as a pass.

All three bounded attempts are retained. Attempt1 stopped at a Python vector
method signature mismatch. Attempt2 rejected the nested propeller disc because
the first version incorrectly required every visual part to attach directly to
the physics body. Attempt3 resolves both probe defects and records the native
sweeps and incomplete depth survey. This survey is PARKED3/3 under the runbook;
do not issue a fourth current-pass attempt under another name.

All 1,079 saved Content packages remain byte-identical to the accepted checkpoint;
production map hash remains `ff410933ff46e82279ddff1ed554f0033dd00a880684194b1fdbe0140ef64ceb`.
Editors29892 and39580 were inspected clean before normal close requests. Both
ignored normal close and were then terminated after exact PID/start/executable
ownership checks. No owned engine or Blender process remains.

Only a read-only Python survey/tool entry point was added. No C++ or assets changed,
so no new build or native suite was run. Current compiled provenance `c934e862`
still validates. The preceding throttle correction remains scoped PASS with9/9
editor Journey tests; previous rendered campaign results remain historical.

Next independent work: test actual powered taxi/control routing after boarding,
full STOW and unmoor, including the berth-to-runway turn; then populated departure,
moving instruments and return/capture/lower/exit. Diagnose the depth survey's
missing bed samples before claiming complete surveyed runway depth. Current
packaging, realistic engine/RPM behaviour, compliant mooring, physical Sense,
visual quality and native90Hz acceptance remain open.

Raw outputs, exact attempted source versions, current source and input snapshots
are enumerated in `manifest.json`. Raw bytes are preserved without line conversion.

All42 payloads (1,653,570bytes) match disk and actual Git-index bytes; see
`index-verification.json`.
