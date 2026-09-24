# First actual flight to the new island

An actual production PIE journey from the normal home spawn reached the destination water
in **59.66764 seconds airborne**. The same aircraft then taxied through the open entrance
into the lagoon. This is desktop evidence driven by ordinary Enhanced Input; no aircraft
pose, velocity, force, physics, focus or ownership override was used. It is not manual,
headset, jetty or packaged-route acceptance.

Placement2: [234000,312000,0] cm, yaw -36.86989764584402 degrees (3.9 km from origin).
Saved map SHA256 `82093c1d44e022725fbfe39b0ee39d05e9bf743e6d790cbb19246f5980fcea9c`.
The initial2.5 km placement was extended using measured aircraft performance. Geometry is
the same17 meshes; the source authoring config is archived and hash-checked separately from
the tunable position. After play, all529 home actor records and1697 non-map packages still
matched the protected home baseline. Editor11052 explicitly saved, audited and closed cleanly.

OUTBOUND1 retained792 samples, a source snapshot, map/DLL/config hashes and event times.
Approximate sample-derived metrics:425 m takeoff,47.4 m/s at liftoff,2788 m airborne track,
36.0 m/s sustained touchdown,293 m rollout. No nonfinite state. Final speed<0.5 m/s and
propeller<5RPM. Last dry sample descended at2.63 m/s; further approach refinement is appropriate.
The samples can be independently summarized using `scripts/game/summarize_new_island_flight.py`.

Failure history remains part of the evidence:

- Baseline DEPARTURE1 flew37.178 s and landed on open sea. It used a steeper approach and
  failed its finite stop gate because it required engine mode Off while a nearly stationary
  propeller retained Stop mode. A later read confirmed full rest, zeroRPM and Off. The review
  pilot now uses the existing runtime hazard threshold (5RPM), without altering runtime code.
- Home TAXI1 overshot a close waypoint and left its artificial x=-20 m review boundary.
  The next run's gradual look-ahead steering aligned cleanly before takeoff.
- TAXI_IN1 traversed the destination entrance at3.29 m/s near its centreline. At localY115 m
  its STOP transition reused the previous phase's age, falsely ending at once with a deadline
  failure. An ordinary engine-stop input stopped the aircraft near localY221 m. Final observed
  speed0.02046 m/s/RPM0.0000297, upright with14 wet probes and no nonfinite. The helper now
  recomputes STOP age and sends an ordinary engine-stop input on finite review failure.
  Its corrected taxi completion still needs replay; the failed result was not relabeled.
- Initial ramp injections were correctly rejected by the raw-key release guard. A normal
  Slate viewport click/release armed it, after which the ramp stowed normally.

Actual cockpit views during flight, after landing and inside the lagoon were inspected.
`evidence.zip` retains the flight receipts, screenshots, executed OUTBOUND/TAXI pilot snapshots,
placement/save and post-flight preservation audit. Earlier baseline pilot source is identified
by hash; it was not snapshotted before the next helper revision. Normal home journey/input
receipts also remain in `D:/SeaplaneVR-Authoring/environment-gates/native/island02-*`.

No C++ or Blueprint changes were required for this checkpoint. The public playable launchers
still select the previous accepted home archive. Next: source/native floating barrel jetty,
water appearance, repeated timed flights, turn-away/return, reference art, performance and
current packaged playability. Read GAME-STATE for current ownership and exact next action.
