# Measured keel pressure and current-mass flight, 2026-09-07

The saved Unreal aircraft now takes off and completes an isolated circuit. The full
flight test still fails its stable landing deadline; the playable PSVR2 game and AAA
environment are not accepted. Campaign `p3-mass-flight` is now parked3/3.

## Change and saved state

Hydrodynamics v5 adds a validated per-strip longitudinal inward normal and uses the
corresponding tangent for planing incidence. Ten normals come from the retained Blender
MCP keel survey, whose three ray spacings agree. Each strip represents both sides of the
hull, so body Y is zero; one-sided triangle normals are not whole-strip forces.
See [the runtime contract](../../vr/KEEL_PRESSURE.md) and [profile](../../vr/hydrodynamics-v5.json).
Closed geometry, v4 station positions, damping/drag, mass, powerplant, control limits and
feedback pilot are unchanged. The strip pressure coefficients remain estimated.

Unreal MCP PID24068 PREFLIGHT/APPLY1 saves only the shared aircraft DataAsset, from
`fe0b9cda…` to `8256bc40f77351a2515afc804177545d5440a7eb7ad163e49d35fcf761fb2611`.
Fresh PID35368 AUDIT1 confirms exact persistence. All1,081 content packages are checked;
the other1,080 packages and complete production/gangway/recovery world observations are
unchanged. Map hashes remain11301bda/a4cfe514/5c6bb6ec. `baseline.json` is the current
Content baseline; unchanged world observations retain the tachometer baseline.

The first discovery request preceded server readiness and received a connection refusal.
Subsequent serial list/describe/inspect calls succeeded. Both clean owned editors ignored
normal close and were terminated after matching PID, start time, binary and clean-state
receipts. No native process remains. No Blender asset mutation was needed this turn.

## Verification

- Build1 PASS85.86s; focused FlightComponent1 PASS1.621552s with zero test warnings/errors.
  Independent10-degree strip pressure5334.154707N, actual COM torque, invariance, flow
  controls, invalid normals and81 passivity samples pass (55 produce pressure). Existing
  closed buoyancy and actual Chaos impulse checks pass. An external HTTP timeout after
  the focused test queue completed is retained in the log.
- Saved-input build2 PASS1.14s, proof `c6bc94a99d8f8435834c0129b40a84398ce48098be9aa8e6bb4db0bf91fc6358`.
  Broad PID13528 native0:27 assertions succeed,26clean and one AdapterExecution external
  HTTP timeout warning; zero test errors and all inputs unchanged.
- Native keel-probe1 compiles the actual kernel/powerplant/buoyancy against fresh MCP
  saved data. Keel-balance1 evaluates24 stationary searches,18converged unclamped.
  A flat-normal null exactly reproduces all17 outputs in24 retained v4 states. The
  low-pitch branch retains positive forward force through35m/s. This study is1/3 complete;
  do not repeat it unchanged. Failed searches and deep nose-down branches are retained.
- Rendered cycle3 PID25520 native255,170.000615 completed simulation seconds. All launch
  inputs remain unchanged. No force clamps, nonfinite state or engine limit intervention;
  managed body detaches before destruction. Takeoff/climb and full circuit assertions pass.

| Recorded milestone | Result |
|---|---:|
| 40m/s and100m altitude reached | 45.065s |
| 360.002-degree circuit complete / engine switched off | 122.882s |
| Peak speed / reported peak altitude | 52.817m/s /124.742m |
| First returning wet sample | 169.986220s |
| Stable landing by170s | FAIL |
| Final speed / vertical speed | 31.691 / -1.041m/s |
| Final pitch / roll | 9.801 /0.101degrees |

Only about0.014s of returning wet contact was observed, versus two seconds required.
The native free-form failure string is empty; the Automation report explicitly fails
the stable-wet-contact assertion. No post-deadline rollout was simulated. The full
trajectory is retained, with a read-only reader analysis and [plot](raw/gates/p3-keel-pressure/flight-trajectory.png).

## Evidence and next work

`payloads.json` binds113 retained payloads (131,894,880bytes) and19 active sources.
`verification.json` records disk and actual Git index/LFS verification. Rebuildable
DLL/object outputs are omitted with their compiler commands, native source and hashes
retained. The executed pre-baseline-update helper is separately preserved under
`raw/gates/p3-keel-pressure/executed`. Archive stdout was copied after producer exit.
The six unrelated tracked working-tree modifications remain unstaged and unchanged.

`current-campaigns.json` reports Chaos CURRENT_FAIL and six other campaigns UNVERIFIED;
their historical outcomes are retained. Takeoff/circuit progress does not pass the full
campaign. Preserve its3/3 cap, the earlier datum-study2/3 and every other parked cap.
Carry approach/flare timing into the next work pass after independent I/J work; do not
rename a fourth attempt or extend the deadline. The populated lagoon, player-controlled
flight, return/mooring/exit, current package, actual Sense controls, moving stereo,
reference-quality visuals and full-route90Hz remain open. The goal stays active.
