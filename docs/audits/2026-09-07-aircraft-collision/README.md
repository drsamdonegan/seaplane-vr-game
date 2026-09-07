# Aircraft compound collision — 2026-09-07

The production aircraft now uses 26 cooked convex pieces on its existing single Chaos
body. This removes the measured false boarding-step contacts while preserving all dock
collision, mass, COM, inertia, flight forces, water behavior and separate player traversal.
The contact mesh already existed; no new mesh was imported.

| Evidence | Result |
|---|---|
| Blender MCP source correspondence | All 26 UCX pieces match pinned source; original 86-object blend remains clean and unchanged |
| Fresh Unreal MCP mesh audit | 26 native convexes each match one source counterpart within 0.005 cm |
| Focused native test | PASS: one actor/26 actual shapes, full measured step-volume clearance, wing obstruction, real impact, invalid-asset refusal, mass and recreation |
| Build | First build failed include/base-pointer typing; second passed in 71.19 s, native exit 0 |
| Broader native tests | 27/27 clean before binding; 27/27 clean again after saved binding |
| Saved asset/fresh editor | One DataAsset reference changed; other data and 1080 other Content packages unchanged; fresh audit PASS |
| Changed production berth | 200 samples / 20.003557 simulated seconds; zero hit notifications with all dock collision enabled |

The previous box recorded 35 hits and settled at 0.691601 degrees roll. The compound
settles at -0.001792 degrees roll, 4.892766 degrees pitch and bow Z 59.273504 cm. It sleeps
after 0.911607 seconds. This is a corrected contact case, not a dynamic mooring or buoyancy
soak pass. Exit floor points remain 154.558/158.826 cm against the 120 cm dock top. Actual
capsule support, dock-relative route/zone geometry and compliant mooring/recovery are next.

![Native berth comparison](comparison.png)

The separate new-convex derivation is parked 3/3: enclosure failed by 0.006365 cm,
numerical inflation required 70.149 cm and was refused, then tail fit 2.472724 cm exceeded
the 2 cm limit at maximum depth 6. No derived asset was saved/imported. Existing-mesh reuse
does not pass that generator's fit gate. Its coarse traversal approximations and neutral
control surfaces still require broader envelope and route review.

Preflight 1 failed a relative project-path comparison before mutation; preflight 2 and
APPLY 1 passed. Fresh AUDIT 1 and changed-body observation 1 passed their scoped checks.
Two comparison-reader attempts encountered missing fields in the older receipt; the third
read the explicitly identified legacy schema and generated the inspected plot. No native
observation was repeated for those host errors. Original failures and executed scripts are
retained. StopPIE restored a clean 288-actor editor; all three editors closed normally.

Current DataAsset SHA-256: `1eb679788fcb52e5b8deaaf9993a81e9c7a0b26f4922c46824a1ded6371eea58`.
Unchanged mesh SHA-256: `4216b5fe5338da673535f86f2ad10b21596e32e80bf34523662eb0b68ce5ba13`.
Compiled proof: `ac707a3b85d7b22c82f9d681ac3cd11506637e5c0734662c230c01dfdb13e697`.
Native source line endings were normalized before compilation; staging preserves compiled
bytes. Three unchanged import helpers also receive byte-preserving attributes so their
Git blobs match the executed files; no helper logic changed. The build retains the
existing `ACharacter::SetBase` deprecation warning.

The [runtime contract](../../vr/AIRCRAFT_COLLISION_IMPLEMENTATION.md), [saved baseline](baseline.json),
[payload manifest](payloads.json) and [integrity verification](verification.json) bind this
checkpoint. Source scripts live in `scripts/game/collision`; asset changes ran only through
Unreal MCP, source inspection/derivation only through Blender MCP. Six unrelated tracked
changes are preserved. Current coverage is 27 valid editor tests and three stale legacy
clients; seven rendered campaigns and the existing package remain stale/unverified.

No full journey, calibrated flight, AAA visual, PSVR2/Sense or native 90 Hz acceptance is
claimed. The goal and all prior parked caps remain active.
