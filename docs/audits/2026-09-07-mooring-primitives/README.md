# Mooring primitives and native inertia correction, 7 September 2026

The production aircraft now explicitly uses its authored inertia without Chaos
conditioning. The replacement mooring mechanics pass native tests, but are not
connected to the saved game. Production still uses the fully locked dock fixture;
return, compliant capture, boarding clearance and recovery remain open.

## Changes

- The managed aircraft body disables inertia conditioning, reports the actual
  native flag and rejects conditioned mass verification. Body recreation and mass
  reconfiguration retain the setting. Mass, COM and the complete tensor are unchanged.
- `SeaplaneMooringPhysics` implements bounded horizontal/yaw capture, full native
  kinetic-energy accounting, a reusable two-body compliant constraint and release
  without a pose/velocity assignment. It leaves heave and rocking free, disables
  joint conditioning/projection and rejects a capture that would add energy.
- `audit_aircraft_balance` now reads the production conditioning flag, actual dock
  constraint axes/bodies/settings, bow socket and completed buoyancy through MCP.

The integration contract and next sequence are in
[MOORING_IMPLEMENTATION](../../vr/MOORING_IMPLEMENTATION.md). Spring/damping values
remain candidates. No zone/component, semantic request acknowledgement, capture
fade, live exit sweep, production binding or compliant recovery is claimed.

## Verification

| Evidence | Result |
|---|---|
| Primitive editor build1 / focused MooringPolicy1 | PASS 9.77s / 0.071308s |
| Inertia correction editor build2 / focused MooringPolicy2 | PASS 60.66s / 0.067170s |
| Broader native editor suite, PID4680 | 27/27 clean, zero warnings/errors, exit0, inputs unchanged |
| Native tether heave test | 40.000000969 cm from 20 cm/s over two seconds |
| Native tether roll / pitch tests | 1.858222307 / 1.134011478 degrees; both free to rock |
| Repeated mechanical capture/bind/release | 100 cycles, one joint, unchanged mass and release velocities |
| Inertia conditioning negative control / recreation | Native enable observed, verification refuses; correction/recreation pass |
| Fresh Unreal MCP PID12652 production SIE | Native conditioning=false, 1,400 kg and authored full mass frame |
| Saved-world/data audit | All three worlds and all1,081 Content packages unchanged |

The analytic capture starts at72.625 J and ends at47.5 J. A separately constructed
coupled-inertia case proves that removing world yaw can add energy and must be
refused. Position/heading boundaries and the strict speed limit are tested.
The mechanical100-cycle test is not a100-event player/lifecycle test or a ten-minute
buoyant bob soak. No rendered client or package was launched in this checkpoint.

Current compiled proof is
`39f660d7b7ce11163cfbddff7dc627e8a2d7deb8ecfa433faee7225096afa623`.
Build1/focused1 predate the conditioning correction; their six executed native
source versions are retained separately under `raw/gates/p3-return-mooring/executed-1`.

## Production observation and limits

Serial MCP discovery/description/inspection succeeds, starts production simulation,
reads the body and fixture, stops simulation and audits the saved worlds. Final
inspection is clean. The owned editor closes normally; no native owner remains.

Actual `DockTransitionFixture` has no second body and locks all three translation
and all three angular axes. Its joint mass conditioning and projection remain
enabled. Body origin is (8665.000153,-15569.999695,11.667001) cm at90 degrees yaw;
the reviewed bow is body (390,0,5) cm. Completed buoyancy is20,011.594 N, displaced
volume2.039918 m3. This exceeds the1,400 kg weight by about6,282 N, showing a material
constraint reaction. Recheck the settled boat/pier/gangway geometry before enabling
the compliant berth; the old held pose cannot serve as that proof.

Saved aircraft SHA remains
`8256bc40f77351a2515afc804177545d5440a7eb7ad163e49d35fcf761fb2611`.
Production/gangway/recovery map prefixes remain11301bda/a4cfe514/5c6bb6ec.
The canonical Content baseline remains the
[keel-pressure baseline](../2026-09-07-keel-pressure/baseline.json); no new baseline
or asset mutation was needed. Blender asset work was not needed for this source fix.

`payloads.json` retains65 payloads (31,033,674 bytes) and16 active source bindings.
`verification.json` records disk and actual Git index/LFS verification. Rebuildable
native binaries are omitted with exact compiler/source/binary hashes retained.
All six unrelated tracked modifications remain byte-identical and unstaged.
Two unchanged Journey/recovery sources needed explicit byte-preserving Git attributes:
the initial index checks refused line-ending normalization, then exact restaging
passed. Their behavior and compiled working-tree bytes did not change.

The strict campaign reader now classifies all seven selected rendered receipts as
UNVERIFIED against the changed native sources. Historical takeoff/circuit progress
and the stable-landing failure are retained; this does not rerun or erase them.
`p3-mass-flight` remains parked3/3, with no fourth/renamed attempt or deadline extension.
Keep every other parked cap. The goal remains active: populated return/exit, current
packaging, actual PSVR2/Sense, reference-quality graphics, moving stereo and full-route
native90Hz are still required.
