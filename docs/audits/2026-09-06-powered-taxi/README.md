# Powered taxi and rudder propwash — 2026-09-06

**Actual powered movement now follows both berth-to-runway turns. The complete taxi
campaign remains FAIL and is parked at three attempts because final stopping has
not passed. The full game, AAA visuals and physical PSVR2 acceptance remain open.**

The first populated-lagoon test exposed a runtime defect: full rudder changed heading
only about five degrees over 28.5 m of travel. The flight kernel used free-stream
speed for all rudder authority and omitted propeller airflow over the tail.

The shared SI kernel now adds an effective rudder pressure increment equal to
`coverage * thrust / propeller disc area`. This uses the ideal far-wake relation in
[NASA's propeller thrust derivation](https://www.grc.nasa.gov/WWW/K-12/BGP/propth.html).
The actual authored disc is 2.4 m across. Coverage 0.7 is a bounded design estimate
from tail/wake overlap; it is not an empirically calibrated S.21 value. Engine-off,
zero-thrust, neutral-rudder and disabled-coverage cases add no moment. The term
works at rest, rotates with the body, and retains the existing free-stream and water
forces. The single solver force owner, mapped controls and physics pose ownership
are unchanged. This is an effective yaw moment approximation; detailed tail side
forces, slipstream/RPM dynamics and aircraft calibration are still required.

The new seventh rendered campaign, `SeaplaneVR.Journey.ClientTaxi`, starts at the
retained approach fixture in the populated lagoon. It uses normal mapped F/S,
LeftMouse, M, I, Up/Down and Q/E events through the actual PlayerController and
Enhanced Input. It performs boarding/calibration, full 90-degree gangway stow and
fixed-fixture release before taxi. It does not write router values, forces,
velocities or transforms to move the aircraft. The target path contains two 35 m
quarter-circle turns, a connector and the x=0 runway straight.

| Attempt | Native result | Observed movement and reason |
|---|---|---|
| 1, before propwash | FAIL, 19.993 s | 78 samples, 28.50 m sampled travel; full rudder cannot hold the first turn and path error exceeds 10 m |
| 2, propwash | FAIL, 75.831 s | 623 samples, 184.05 m sampled travel; both turns and 162.27 m route progress, then engine-off stop at x=3.184 m / heading=84.347 degrees fails the 2 m / 5 degree limits |
| 3, slower approach | FAIL, 76.038 s | 625 samples, 184.65 m sampled travel; both turns, but tighter shutdown preconditions never all align, so power remains on and the aircraft passes roughly 10 m beyond the path endpoint |

Attempts 2/3 peak near 5.46/5.49 m/s. Both remain wet and collision-free until
refusal. Attempt 3's last sampled x=1.049 m, heading=93.217 degrees and speed=1.899 m/s
are not a stopped success. Its final path error exceeds 10 m. No thresholds were
relaxed. There is no fourth taxi attempt in this campaign.

![Native taxi trajectories](raw/gates/p3-taxi/taxi-trajectories.png)

The native test sweeps actual assembled aircraft bounds against the populated
world between completed observations and verifies the real gangway/aircraft poses,
body identity/epochs, focused input ownership, wet contact and unclamped forces.
It bounds speed to 8 m/s, path error to 10 m, roll/pitch to 10/12 degrees and altitude
to -1..2 m. Passing would require engine-off, zero throttle, speed below 0.5 m/s,
x within 2 m, y in -85..-30 m, heading within 5 degrees, two seconds of neutral wet
idle and sufficient real travel/samples. None of these attempts passes all of that.
The test is mapped desktop evidence, not a physical keyboard/Sense playtest, full
shore journey, pixel review, depth survey, rotating sweep certification or return.

## Verification and remaining work

- Build 1 adds the test and host evidence contract; 9/9 editor Journey tests pass.
- Build 2 adds runtime propwash: PASS, 341.53 s / 28 actions. Focused FlightComponent
  PASS, 0.1491 s, then all 27 editor/common tests PASS with zero test warnings/errors.
  The build retains an existing unrelated deprecated SetBase warning.
- Native kernel regression covers analytic SI magnitude, actual DataAsset snapshot,
  rest, opposite rudder, neutral/engine-off/zero-thrust, disabled coverage, banked
  body covariance, cruise force preservation and invalid configuration rejection.
- Build 3 changes only the test pilot approach/stop preconditions: PASS, 13.60 s /
  four actions. Nine Journey tests pass again, zero test warnings/errors. The
  previous 27-test receipt predates this final test-source revision.
- Fresh serial Unreal MCP audits in owned editors 26592, 39784 and 34192 verify the
  complete production/fixture worlds and all 1,079 saved content hashes. Audits 2/3
  additionally verify the actual DataAsset defaults and propeller/rudder geometry.
  Editor 26592 closes normally; 39784/34192 ignore normal close and are terminated
  only after clean-world and owned PID/executable/start-time checks.
- Production map remains `ff410933ff46e82279ddff1ed554f0033dd00a880684194b1fdbe0140ef64ceb`;
  fixture remains `67342b71feaa9557113d0a28603160fb458f1e07ad24afbbf29a635be3b91a22`.
- Current compiled proof is `11e141e8cefe894f99813d55486397dce2614074d5a5e6a08f4aef1d7bba168b`.
- Host controls: 74 completion, 29 selected-reader, 13 gate and 23 coverage cases
  pass. An early six-scenario gate loop failure is retained before its seven-scenario
  correction. Synthetic fixtures remain host logic tests only.

Rendered isolated-flight regression, existing `chaos-rendered-p3-20260906` cycle 2:
**PASS**, PID 18416, native exit 0, inputs unchanged. It uses the actual production
DataAsset, including 2.4 m / 0.7 propwash settings, and completes takeoff, a
360.0004-degree circuit, engine cut and stable landing in 160.802 completed solver
seconds (161.622 wall seconds). Maximum altitude is 120.495 m, speed 50.628 m/s;
130,245 completed records are observed. It remains an isolated flight test using
normal router commands, not a populated departure/return or physical Sense journey.
No repeated passing cycle 3 is needed. All owned clients/editors have exited.

The catalogue now comprises 27 editor/common identities, three legacy client tests
and seven separately required rendered campaigns (37 total). This is not a claim
that all 37 currently pass. Taxi's explicit selection is its actual failing third
receipt. Prior native passes remain historical when source/assets differ.

Next: preserve the taxi stopping blocker; retain the passing airborne regression,
then progress moving cockpit instruments, actual tracked controls and the populated
flight/return/capture/lower/exit journey. A stale mooring-release status prompt was
also observed during taxi and needs its own correction. The old water/detail/depth
survey and other parked scopes remain parked. No new package or visual acceptance
is claimed. Raw native results, failures, build inputs and exact source revisions
are retained in `manifest.json`.

All 407 retained payloads (117,679,098 bytes) match disk and the actual Git index.
See `index-verification.json`; `verify.py` repeats this exact manifest check.
