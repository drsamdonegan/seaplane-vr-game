# Moving throttle grab target — 2026-09-06

**The runtime grab target now follows the retained throttle position. Physical
Sense interaction and the full flight journey remain unverified.**

The previous acquisition code measured the hand against the idle anchor. The saved
lever travels18cm, while acquisition permits12cm. A hand on the lever above two-thirds
throttle could therefore fail to acquire it after release. At full throttle the
target was18cm behind the visible control.

`SeaplaneCockpitControlMath.h` supplies the shared rail pose used by both input
acquisition and visual presentation. Hand displacement is projected onto that
authored rail; acquiring without moving preserves the previous throttle setting.
Pulling a fully advanced lever back9cm gives half throttle. The original0.75/0.25
grip thresholds, release barriers,12cm acquisition radius,4cm hand-clearance query
and60cm hard hand-travel boundary from the idle anchor are retained. Stick and
fallback-control ownership rules are unchanged. Detents remain future work.

| Verification | Evidence |
|---|---|
| Editor build1 | PASS48.19s,8actions |
| Focused PresentationMath1 | PASS0.008048s; zero test warnings/errors |
| Broader editor Journey1 |9/9 PASS; zero test warnings/errors |
| Fresh Unreal MCP, PID20212 | Complete production world unchanged; saved throttle/grip/travel bindings verified |
| Saved content | All1,079 packages unchanged; production map remainsff410933 |
| Build provenance | `c934e8620b44fc8fca19ed2b40b6647f21ee0d874a6aa3f22adfb54eb1401fba` validated after tests/audit |

Native math tests reproduce the old18cm-versus12cm failure and check all five
retained settings, acquisition without a jump, pulling back, transverse movement,
endpoint clamping and a translated/banked aircraft basis. These tests exercise
Unreal transforms and the actual runtime rail functions; they do not exercise a
tracked controller, the complete grip state machine or moving-flight occlusion.

The MCP audit reads the actual production actor's
`/Game/SeaplaneVR/Aircraft/CockpitClose_V1/Throttle` mesh, direct PhysicsBody parent,
NoCollision/no-simulation/no-auto-weld state, reviewed idle anchor and actual
presenter/explorer travel values. The native idle grip is approximately
`(120.000008,-45,40)cm` in the aircraft physics frame. The mesh origin agrees within
0.000001cm. Both travel values are18cm; native grab radius is12cm and thresholds
are0.75/0.25. Predicted rail positions in the audit are labelled as derived
bindings. The audit does not move the control or substitute for a playtest.

All nine editor Journey identities pass: AnalogReleaseContract, GangwayMath,
MooringBinding, MooringPolicy, PresentationMath, RecoveryCollision,
SeatTransformContract, TeleportCollision and TeleportTracking. This is a focused
subset of the unchanged27 editor/common inventory, not a new full coverage pass.
The six selected rendered campaigns are now UNVERIFIED against the changed source
inventory. Their previous native results remain historical; no failure of the
underlying gameplay is inferred from missing current bindings.

The clean audit editor ignored its normal close request. Its exact owned PID,
executable and process start were checked before termination. No owned engine,
Blender or build process remains. No asset mutation, screenshot, new package,
physical PSVR2 test, flight/landing/return or visual acceptance is claimed.

Next: populated departure and moving cockpit controls/instruments, then the full
return/capture/lower/exit path. The reference visual target, compliant mooring,
realistic engine/RPM behaviour and physical PSVR2/native90Hz acceptance remain open.
Raw output and exact source snapshots are listed in `manifest.json`.

All39 retained payloads (1,554,569bytes) match both disk and actual Git-index bytes.
The verification receipt is `index-verification.json`.
