# Dock-relative approach and exits — 2026-09-07

The production approach and two exit floors now belong to the fixed dock hinge. They
stay on the 120 cm deck when the aircraft moves. Previously the aircraft-relative exit
markers rose to 154.558/158.826 cm at the measured settled pose, beyond the floor sweep.
Unreal MCP saved only four gangway instance fields in each of three levels. Aircraft
pose, mass, forces, collision assets, seat markers and the other 1078 Content packages
are unchanged. This closes the measured exit-anchor defect; the whole journey is open.

| Evidence | Result |
|---|---|
| Editor builds 1/2/3 | Native exit 0; 102.12 / 10.24 / 6.47 seconds |
| Focused RecoveryCollision 3 | PASS, 0 errors/warnings, 0.030784 seconds |
| Actual saved geometry | Both exits across 27 aircraft poses: 54 successful native queries |
| Refusal controls | Missing/wrong/disabled deck, incomplete footing, raised legacy marker, blocked body and tall head refused; removal/profile restoration restores access |
| Broader editor suite | 27/27 PASS, native exit 0; one unrelated LogHttp connectivity timeout warning |
| Unreal MCP | PREFLIGHT 2, APPLY 1 and restarted AUDIT 1 verified all three levels |
| Live production PIE | Four exact runtime queries pass: two exits at tracking Z 170/200 cm with nonzero room-scale XY and a supplied 15 cm tracking-floor offset |

Runtime exit queries require the bound, stationary BOARD gangway and its exact
CrossarmQuery support. They check an upright standing capsule, five sole rays, water
depth and the restored tracked-head volume against the actual world. The fade transition
repeats those queries before committing. The first movement update refreshes its floor.
The approach derives its capsule height from the player. Legacy fixtures with no gangway
retain their existing markers; a missing/unreviewed production gangway refuses access.

Focused cycle 1 had 58 errors because both newly loaded meshes were still compiling;
UE5.8 deliberately skips StaticMeshComponent physics creation in that state. Cycle 2
waited for mesh compilation and verified both native bodies: all 54 pose queries passed,
but two later controls failed after disabling/re-enabling deck collision. The engine
invalidates the named profile on that flag change. Cycle 3 restores the full reviewed
profile and passes every control. Native runtime code was unchanged after build 1.
The suite remains capped at three; no fourth focus cycle was used.

MCP preflight 1 failed after its read-only measurements because the world observer's
Color string contains a process allocation address. Preflight 2 uses the repository's
existing comparison that ignores only that address, preserving the full color payload.
No tolerance or collision requirement was relaxed. All original receipts are retained.

The geometry grid covers heave -40/0/+40 cm and pitch/roll -8/0/+8 degrees at yaw 90.
It tests placement against actual meshes; it does **not** prove that the current fixed
mooring permits or controls those motions. The live PIE player was Suspended without
tracking. Queries supplied synthetic head transforms and made no player/body pose writes.
They do not establish locomotion, boarding, calibration, fade, Sense inputs or exit action
execution. StopPIE restored a clean 288-actor editor; all three editors closed normally.

Current native proof: `ca45f7e126625e6175eb4e2b590ee5c19875fe072c2282777f1bc4f5be6127cb`.
Source line endings were normalized before builds; staging preserves those exact bytes.
The existing SetBase deprecation warning remains. No asset geometry needed Blender work
in this step. Scene changes used the configured serial Unreal MCP endpoint.

The [payload manifest](payloads.json) binds exact ZIP members, sources and compiled-product
hashes. [raw.zip](raw.zip) includes original failures, native reports, world observations,
map backups and execution receipts. The [baseline](baseline.json) binds all saved Content;
[verification](verification.json) reports archive integrity separately from acceptance.
The archive retains286 exact members (289,712,782 bytes), compressed to51,257,302 bytes,
and145 active sources. Six unrelated tracked changes remain byte-identical.
Index verification also identified five existing Python helpers whose Git line endings
differed from the executed files. Their byte-preserving attributes now retain the exact
executed bytes; helper logic and working files were not changed.

The current package and three legacy client receipts remain stale; seven rendered
campaigns remain unverified. Compliant mooring, full flight/return/recovery, AAA visuals,
actual PSVR2/Sense and native 90 Hz acceptance remain open. All prior parked caps persist.
