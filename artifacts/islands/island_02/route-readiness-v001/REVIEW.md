# AAA192 — actual departure, flight, arch taxi and jetty arrival

The delivered softer caustics and home-island refresh remain in `new-island-velocity-1`.
This stage changes no art, aircraft physics, saved assets or package selection. It checks
the current production map through ordinary desktop movement and input in Unreal PIE.

The fresh 625-actor world matches H182/H191 after normalizing only transient pointer
addresses. The map, renderer configuration, launcher selector and all previously dirty
tracked files remain identical. `route-summary.json` and `native-evidence.zip` retain
the results and raw records.

Verified in one uninterrupted PIE journey:

- Native character walking from the home start to the pier and boarding approach passed.
  Normal boarding and sitting confirmation succeeded.
- Two normal Slate viewport left clicks established button release and raised the ramp.
  The mapped M key released mooring. Flight controls and focus guards stayed intact.
- The existing feedback pilot took off, flew to island 02, landed offshore and stopped
  with the engine off. Airborne duration was **59.7529 completed-physics seconds**.
  This is simulation telemetry, not an independently measured wall-clock flight duration.
- Taxi through the natural arch passed. Across local Y=0..135 m, 275 retained samples
  stay within 0.346 m of the passage centreline, with pitch below 0.701 degrees and roll
  below 0.151 degrees.
- A stage-local copy of the arrival pilot targets the shortened jetty at local Y=225 m.
  The old Y=208 m target was 10.493 m short of the new deck's seaward end. Original dirty
  scripts and configuration are untouched. The copy changes paths, target Y and its
  corresponding longitudinal taxi guard; no physics or aircraft pose changes.
- Arrival stopped alongside the jetty. Two native observations each found no obstruction
  in 80 conservative aircraft/ramp component queries. The final stationary observation
  bounds the nearest float/fender gap to **2.172–2.443 m**. That exceeds the 0.5–2 m close
  berth target, so the ten-second close-berth gate remains open. These are distance bounds,
  not an exact nearest-distance measurement.

All 2,355 flight/taxi/arrival samples retain valid completed physics, ready controls and
finite positions. Three actual cockpit images were viewed: outbound, under the arch and
at the jetty. These are native frames, without camera repositioning or image retouching.
No continuous moving video, manual, packaged-input, headset or performance pass is claimed.
The return flight is still unrun.

## Operational findings

The first editor (13972) was terminated during the legacy SURVEY operation's redundant
whole-content hashing. It had captured the matching native world but did not complete
SURVEY_PASS. Do not reuse that broad operation for a route preflight: it hashes all
3,959 assets, 15.447 GB, twice. A clean-world check and scoped observation suffice here.

The first action-only ramp pulse was consumed by the release guard. A diagnostic using
UE's `Input.+key` / `Input.-key` console commands did not operate the ramp and hit its
wall deadline; its rejected source and result remain. Ordinary Slate clicks succeeded,
with `SENSE_INPUT_ARMED`, pressed-action and stowed-gangway log evidence. No readiness,
raw-key-release or focus checks were overridden.

Editor 19468 stopped PIE and closed normally with OS exit 0. The temporary dispatcher
entry was removed; the stage helper is deliberately not registered. No native owner is
left running. The current packaged test plugin is a stub, and the boot observer is
read-only: neither is an input-driven packaged route harness. The legacy AutoFly path
writes another actor's input router and does not cover the normal boarding journey.

An old, unselected `build-cliff-foot10-1` archive was moved from C: to a D-backed junction
at its original path. All 58 files / 2,290,915,415 bytes match before/after hashes. C: now
has about 2.35 GB free. The current playable and its rollback archive were not moved.

## Resume

Read the current GAME-STATE first. Reuse the successful normal-input departure and arch
route. Inspect the arrival trajectory and refine the final lateral/heading alignment;
the current pilot settles around local X=-5.37 m, Y=223.89 m, heading 45.17 degrees rather
than the intended X=-4.1 m and aligned heading 53.13 degrees. Preserve the current art and
physics. Validate actual float/fender distance and all-part clearance throughout a
ten-second stop, then address the return route. Do not count the old Y=208 target as a
berth, repeat art construction, or relabel editor evidence as a packaged/headset result.
