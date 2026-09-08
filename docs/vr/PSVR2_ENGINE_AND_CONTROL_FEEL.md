# Engine drone and hand-control response

The September 8 headset test identified an obvious repeating engine clip and overly sensitive airborne stick response. Work stays in the isolated controls checkout; environment assets and the saved aircraft aerodynamic coefficients are preserved.

## Investigation and plan

The running sound was a 3.65-second excerpt of the startup recording. Its pitch and its supposed load gain both depended only on RPM, despite completed physics already exposing engine torque, propeller torque, speed and water drag. Replace that excerpt with continuous synthesis, consume the existing powerplant telemetry, and give hull drag and airflow their own sound contributions.

The virtual stick chose the larger translated/tilted hand signal on each axis and mapped it linearly to elevator/aileron input. Half travel (6 cm or about 12.5 degrees) commanded about half deflection instantly. At cruise speed that produces a large aerodynamic moment. Use a gentle centre curve, a small neutral band, and a short time-based hand filter; preserve full travel, physical handle ownership, release behaviour and all existing thumbstick exclusions.

The force kernel already models dynamic pressure, induced drag, static stability and pitch/roll/yaw rate damping. Verify that damping opposes rotation and grows with airspeed before changing coefficients. [FAA Airplane Flying Handbook, chapter 3](https://www.faa.gov/sites/faa.gov/files/regulations_policies/handbooks_manuals/aviation/airplane_handbook/04_afh_ch3.pdf) describes control pressure from airflow and engine sound as useful flight cues. These references support the approach, not numerical calibration of this fictional aircraft.

## Implementation

The engine uses a continuous phase oscillator with propeller harmonics, combustion harmonics and filtered noise. It has no short recording to restart. Frequency follows solved shaft RPM; engine torque and propeller load change its strength and tone. The startup one-shot remains, then hands over to the drone. Stopping removes combustion while the spinning/windmilling propeller remains audible.

Water rush follows actual hull drag and wet contact; it fades out at liftoff. Air rush follows speed, including an engine-off glide. Water drag does not directly impose a fictitious engine RPM drop. Targets smooth on the audio thread over 120 ms, independent of frame rate. One synth voice replaces the previous run voice, keeping six managed sources. No UObject or physics access happens on the audio render thread.

Hand inputs have a 2.5% neutral band and a linear/cubic response mix. Cubic weight rises from 55% below 20 m/s to 72% at 55 m/s, giving more precision around centre as speed increases. A 70 ms time constant reaches 90% of a new input in about 160 ms. Full positive/negative travel remains available. Releasing a handle, clearing controls or losing ownership clears filter state immediately. The throttle rail remains positional and retains its setting on release. Rudder uses the same progressive hand response.

This is virtual control feel, not physical force feedback. The aircraft remains a simplified aerodynamic model without a gusting air-mass simulation or measured S.21 flight calibration. Random camera motion and arbitrary global damping were not added.

## Validation

Evidence is under `logs/psvr2-engine-feel/`. `editor-build-1.log` succeeds; `tests-1/index.json` records 21 passed, zero failed/skipped (Journey, Audio, Physics.FlightComponent and PromptLifecycle). `audio-enabled-1/index.json` records two Audio passes with the WASAPI mixer enabled at 48 kHz; the first pass used `-NoSound`. These are automated output/lifecycle checks, not human listening acceptance.

The saved production aircraft tuning produces a half-travel moment ratio of 0.493 at 40 m/s relative to the previous linear mapping, in all three control axes. Full endpoints retain authority. Both signs of pitch, roll and yaw damping remove rotational energy and double their damping moment when speed rises from 20 to 40 m/s. Actual hand/router/Chaos integration still accelerates under retained throttle and changes heading using the dedicated rudder; thumbstick exclusions, release and reset tests pass.

The continuous renderer's steady-cruise one-second RMS ranges from 0.05729 to 0.05792 (about 1.1%); peak is 0.14294, maximum adjacent sample change 0.01626. It passes callback-boundary continuity, nonidentical 3.65-second motif, torque/load mapping, wet/dry separation and stop/invalid-input decay checks. `engine-transitions.wav` is a 30-second production-generator preview with five-second sections: idle, water acceleration, cruise, reduced power, engine-off glide, stopped. This is a designed sound, not a recording of the actual aircraft or a headset capture.

The next headset comparison should cover idle and throttle changes, water acceleration/liftoff, steady cruise, gentle bank/pitch corrections, grip release, and engine-off glide. Sound preference and physical control feel still need the user's listening/flying judgement. The earlier full-flight automation landing deadline failure remains unresolved; this change does not claim a complete takeoff/landing acceptance pass.

Development package `tools/psvr2/.local/packages/engine-feel-1/Windows` succeeds from implementation commit `73eaac39`. All 166 source/config/shader/project input hashes are unchanged across packaging, and the archived renderer matches the newly built executable. The isolated PSVR2 launcher's machine selection points to this package with the existing 70% render scale and 4x MSAA. A dry-run launch manifest is saved as `next-launch.json`; the game is left closed for environment authoring. This package contains the previously tested island assets, not a new integration of the parallel environment task's latest art.
