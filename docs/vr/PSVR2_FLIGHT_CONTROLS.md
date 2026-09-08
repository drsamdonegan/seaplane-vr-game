# PSVR2 flight-control follow-up — September 7, 2026

**Historical controls:** the later [physical cockpit update](PSVR2_PHYSICAL_COCKPIT.md)
replaces the thumbstick and face-button flight commands below.

The player could release the mooring and move the stick but could not accelerate,
steer or take off. The earlier `controls-1` log confirms mooring release followed
by a cockpit head-collision suspension, but did not record engine/throttle/axis
values. It cannot establish the exact power state of that flight.

## Corrected behavior

- A held flight stick accepts wrist tilt as well as hand translation. The initial
  grip orientation is neutral; commands use the aircraft's frame. The stronger
  signal per axis wins, avoiding double sensitivity during a normal lever arc.
- After the initial release check, L1/R1 may be held while reaching for a handle.
  Acquisition still requires the actual reach radius and unobstructed hand space.
- The left thumbstick raises/lowers throttle even while L1 holds the lever.
  Releasing the thumbstick or grip retains the new power setting without a snap.
- The guide distinguishes engine OFF, STARTING, RUNNING and failed startup.
  It asks for one Cross press and then a wait, instead of repeating an instruction
  that would toggle the engine off while it was cranking.
- Live cockpit feedback shows RPM, power, speed, rudder and successful grip states
  four times per second. One log record per second preserves the corresponding
  commands and completed physics, so the next headset attempt can be diagnosed.
- Tutorial progress requires a real pitch/bank command and increased throttle;
  grabbing an unmoved handle no longer completes those steps.

## Flying

Raise the ramp with aimed R2 while the engine is off and power is zero. Press
Square to release the mooring. Press Cross once and wait for **RUNNING** and RPM.

**Left thumbstick up/down changes power; left/right is rudder steering.** Use
modest power to line up on clear water. Banking the flight stick alone does not
turn the aircraft effectively while taxiing. Increase power for the takeoff run,
then gently pull back as speed builds.

Alternatively, hold L1 at the throttle and move it forward for power. Hold R1 at
the flight stick: tilt/move backward for nose up, sideways for bank. Release R1
to centre the physical stick. The right thumbstick remains pitch/bank fallback.
Circle and Triangle operate pitch trim. Cross again stops the engine.

## Verification

Evidence lives in `logs/psvr2-flight-controls/` in the isolated playtest checkout.
`editor-build-1.log` passed. `tests-1/index.json` records 18 successes, no failures,
no skipped tests and no test warnings. This includes serialized Sense mappings,
release guards, Journey checks, flight component/propwash checks and native prompt
rendering. The exported cockpit readout was visually reviewed and fits the panel.

The new `Sense.HandsDrivePhysics` test moves actual motion-controller components
through the player callback and ownership path into the production input router
and Chaos body. It verifies grip acquisition, wrist tilt, physical throttle,
thumbstick power while gripping, retained throttle, neutral release, actual engine
RPM/thrust/acceleration and powered rudder heading response. It uses saved aircraft
data in an isolated dry, gravity-free test; full water takeoff is checked separately.

These are automated checks. Physical PSVR2 takeoff acceptance remains pending.

`Flight.ChaosJourney` was also run first uncapped in the standalone editor client,
then in the fresh packaged game with `t.MaxFPS=90`. Both runs took off, passed
the 40 m/s and 100 m climb requirement, completed a 360-degree circuit and kept
finite physics without water force clamps. Both **failed the complete test**:
the automated engine-off return did not establish two seconds of wet contact by
170 simulation seconds. This landing-automation limit remains unresolved; no gate
or flight-model tuning was changed to conceal it.

The packaged run entered climb at 26.47 seconds, passed the climb requirement at
45.03 seconds, and completed the circuit at 122.85 seconds. Maximum altitude was
124.74 m and maximum speed 52.82 m/s. `packaged-flight-summary.json`, the report,
and the full trajectory retain the evidence. The 90 Hz cap describes the test
client, not a measured headset performance pass.

## Playable build

Controls are committed as `079c56f0`. `package-1.log` records BUILD SUCCESSFUL
with native exit 0. All 156 source/config/shader/project input hashes remained
unchanged across packaging; executable/container hashes are in `package-files.json`.
The machine launcher now selects:

`C:/Users/User/Desktop/seaplane-vr-playtest/tools/psvr2/.local/packages/flight-controls-1/Windows`

The interactive build launched at 20:09 Sydney as renderer PID 44804. Its
`headset-run-1/game.log` confirms both labelled Sense models, the initial button
release check and the active aircraft solver. The startup retains the known
visibility-mask fallback; no late-update ensure or OpenXR swapchain error was
observed. This package preserves the previous island and quieter audio inputs;
the environment task's subsequent grass checkpoint is a separate pending handoff.
