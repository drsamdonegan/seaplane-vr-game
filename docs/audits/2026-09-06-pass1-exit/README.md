# Pass 1 work checkpoint — 6 September 2026

The game has a verified packaged shore startup, but is not yet a complete playable
PSVR2 journey and is substantially below the reference visual target. Unreal is the
only runtime; Blender remains the asset authoring tool. Reference scale is flexible.

The complete audit ran from 16:02:19 to 16:08:35 UTC on 5 September (6 September locally),
about 6 minutes 16 seconds. Its 124 rows contain **42 PASS / 15 FAIL / 67 SKIP**.
The wrapper exit code is zero despite failed gates. The [complete report](full-suite/gates/pass1-full-20260906/latest.json),
[native producer archive](full-suite/manifest.json), and [seven current editor views](views/manifest.json)
are retained. Captures are static Unreal MCP Game Views of the saved production map;
they do not prove gameplay, a completed flight route, stereo, or the graded capture pipeline.

## Verified and missing

| Area | Evidence and remaining work |
|---|---|
| Build and tests | Clean editor build PASS, 24 editor/common tests PASS, legacy input replay and Chaos lifetime PASS. |
| Flight smoke | FAIL: maximum speed 0.0 m/s, altitude 1.1 m, pitch 0.0 degrees; no takeoff or landing. Three assertions fail. The solver registered; the control/telemetry cause still needs diagnosis. The earlier isolated ChaosJourney pass is separate historical evidence. |
| Test coverage | Exact automated inventory 27/27 executed, product result FAIL. Three additional current campaigns remain UNVERIFIED; all 30 identities are required. |
| Current package | [Package/startup evidence](../2026-09-06-journey-package/README.md): Development archive at `gates/journey-package/build-startup-fix-1/archive/Windows`, 51 payload files and 1,236 cooked packages. Native shore boot PID5928 passes all 19 checks in 3.1417 s. |
| Playable journey | G-JOURNEY UNVERIFIED. No current full approach, board, calibrate, taxi, takeoff, return, moor and exit on PSVR2. ClientBoarding ended Pass 1 PARKED at 3/3. Teleport, trim and reset remain implementation gaps. |
| Visuals | G-VISUAL FAIL in manual review; aggregate still labels it SKIP because no accepted current submission exists. No forest, plain dock, coarse aircraft, repetitive cliffs and pale water. Startup displays 34 unbuilt-lighting objects. |
| Performance | UNVERIFIED/PARKED: current production probe refuses because there is no validated independent-aircraft route and native workload proof. No current flight frame-time denominator or named cost. Old fixed-camera numbers are diagnostic only. |
| XR | Actual PSVR2 system/session/Sense interaction and comfort remain unverified; the recorded OpenXR instance conformance failure remains open. |

The full audit also refuses current graded captures (missing fresh map proof excluding
`gen:perf`), and rejects stale legacy VR, package, world, water, aircraft, level, surface
and foliage receipts. These failures are retained; current startup proof does not
silently replace their broader contracts. Editor-client logs include experimental Python
toolset initialization errors, even where the exact native test passes.

## Visual review

| Style row | Status | Current observation |
|---|---|---|
| Landform/composition | FAIL | Lagoon and an exit exist, but bare terraced slopes and a visible square ocean boundary dominate exterior/aerial views. The provisional departure camera shows fragmented faces; determine whether it intersects terrain or exposes a mesh/LOD defect before asserting a route defect. |
| Rock/shore materials | FAIL | Strong repeated horizontal bands; blank sand and orange slab dock lack believable detail and contact. |
| Water | FAIL | Pale blue/beige at shore and cockpit, weak turquoise/deep-blue separation, conspicuous backing boundary from above. |
| Vegetation | FAIL | All 21 derivatives exist, but 18,367 planned instances are absent. |
| Lighting/atmosphere | FAIL | Readable daylight/sky, unfinished indirect lighting and lighting-build warning; no continuous stereo review. |
| Aircraft/cockpit | FAIL | Red paint and readable static gauges are progress; exterior is coarse, gauges/switches decorative, dock intrudes in the seated composition. |
| Integration in VR | UNVERIFIED | No current tracked-head/Sense flight route or device performance proof. |

Views: [beach](views/beach.png), [pier](views/pier.png), [cockpit](views/cockpit.png),
[taxi area](views/taxi-area.png), [provisional departure camera](views/departure.png),
[exterior](views/exterior.png), [aerial](views/aerial.png).
All seven were inspected. Map SHA remained
`5a73e28e98b9edb144384015b2d1fda881333eebef39de2c074a886f42cb6bca`.

## Pass exit and carry-forward

Pass 1 exits as an **unfinished work snapshot**, not a release or L1 acceptance. The
full suite, current views, build/startup evidence, explicit performance refusal and
unverified headset checklist are supplied. Reviewed authored content was committed in
the preceding checkpoints; unrelated untracked assets are not swept into this tag.

Pass 2 first clears inherited L1 gaps, in track order. A reconciles scoped current
evidence, B checks actual departure-camera placement/geometry, C records lighting bake
readiness, D resumes the prepared dock correction, E addresses water depth/reflection,
F resumes the corrected foliage placement after fresh source/native checkpoints,
G retains cockpit/aircraft gaps, H diagnoses flight smoke, I reruns corrected boarding
and implements missing controls, J packages and verifies the complete journey, and
K measures only a valid current flight workload. Three-cycle limits restart only at
this recorded pass boundary, with all prior failures retained. No L2 polish displaces
an inherited playable or visual blocker.

Headset checklist remains open: current shore tracking; Sense approach; board/calibrate;
physical controls/departure; circuit/landing/mooring/exit; reset/focus recovery; approved
moving stereo graphics; native 90 Hz route and soak measurements. User testing is not
requested for features that are still missing.
