# Seat adjustment collision guard — source candidate

Status: source reviewed only; no Unreal build, client or physical-headset execution.

The recovered boarding source's nominal 10 cm head sphere has 12.0000076 cm margin to the wing. Its 5 cm grid tested 35 XY points at each Z level: all points through +10 cm Z were clear (minimum margin at +10 was 2.0000076 cm), while 25 of 35 at +15 cm intersected the wing by about 3 cm. These are sampled source measurements, not a continuous safe adjustment range. Evidence: A's `docs/audits/2026-09-05-aircraft-boarding-source/candidate-v2/clearance-verification.json`; the nominal eye is Hull-relative Unreal `(90,0,89.9999914169)` cm.

Previously `SeatAdjustmentCm` was only clamped to ±15/±10/±15 cm. It remains an `EditDefaultsOnly` value with no mapped runtime adjustment action. Calibration claimed controls and faded in before the post-physics follow code moved the tracking basis and checked head overlap. That later suspension did not reject an obstructed authored adjustment before its first application.

The bounded correction checks the actual registered simple traversal collision before board/calibration, suspended-seat resume, reference-reset calibration and each seat-follow transform. A 10 cm sphere must be clear at the nominal and adjusted eye and along the segment between them. The broad numeric limits remain unchanged; obstructed/nonfinite candidates are rejected, never silently moved to a guessed safe height. The candidate actual tracked-head pose is also checked before applying the scripted tracking transform. Physical head movement still requires the existing fade/suspension guard; no headset comfort claim is made.

`IsSetupReady` now explicitly requires Camera blocking on the separate query traversal mesh, Camera ignoring on the broad physics box, and resolved collision complexity other than complex-as-simple. This closes the false-clear path where an ignored Camera channel could make an overlap query appear safe. The guard ignores only the explorer itself, preserving aircraft and world obstructions.

Required next verification on the integrated source and actual imported collider:

- Editor target build and existing focused Journey tests, then the correctly authored flat boarding client.
- Nominal/default and an actually clear adjustment reach seated calibration; an actual upper-wing collision remains unavailable/under fade without claiming controls or moving the tracking basis into it.
- Camera-ignore, absent/unregistered query geometry, complex-as-simple, nonfinite adjustment, start-overlap and an obstruction between otherwise clear endpoints are rejected.
- Physical head movement into/out of the cockpit, recenter and focus recovery preserve the tracking/fade/control guards in the headset.

The fixture must first reconcile A's Hull-relative anchors/collider with the earlier S21_Root-relative visual Blueprint. Its 15.0000009537 cm origin difference is a separate asset-integration concern. No reviewed asset flags, source clearance result or product gate are promoted by this patch.
