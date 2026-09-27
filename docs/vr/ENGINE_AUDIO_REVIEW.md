# Engine audio review — 25 September 2026

The requested character is an older, slightly worn but serviceable engine, with
consistent idle and a clear response to throttle.

The existing running sound already used continuous synthesis instead of the old
3.65-second recording. The remaining movement defect was in the world subsystem:
both engine emitters were relocated only during the approximately 10 Hz ambience
scan. At 40 m/s this leaves up to 4 m between source updates, changing source/listener
distance and direction even while seated. Listener discovery also gated engine
parameter updates.

Startup and running emitters now attach to the aircraft root at the propeller
station. Engine targets update every game frame, independently of the shoreline,
trees, birds and listener lookup. Completed physics still supplies RPM, engine
torque, propeller load, water drag and airspeed; no flight coefficients change.
The procedural rotor continues at cranking RPM beneath the startup recording,
retaining phase when combustion catches and the recording fades.

The synth adds unequal cylinder beats, smoothed firing variation, lower exhaust
harmonics and restrained valve chatter. Wear is strongest at idle and settles
under higher RPM. It never drops firing events or invents RPM fluctuations. Gain
and tone still respond to actual shaft torque/load; water and airflow remain
separate. Ignition off removes combustion character while allowing rotor coast
and engine-off airflow. Oscillator/noise state survives audio callback boundaries.

`EngineWear` is a config property of `SeaplaneIslandAudioSubsystem`: default 0.65,
bounded to 0..1 by the renderer. Zero removes the additional worn character. The
existing `EngineVolume` controls overall level. The authoring configuration script
also retains this default on regeneration.

Validation evidence belongs in `gates/engine-audio-review` (a junction to D:).
The final Development editor build passed. `tests/index.json` reports all three
Audio tests passed, zero failed/skipped, with the native audio mixer initialized.
The powerplant fixture measured 593.04 RPM at initial idle, 1924.32 RPM at full
throttle and 607.98 RPM on returning to idle; full/idle RMS ratio was 1.911.
Steady cruise RMS was 0.05767–0.05862 (under 2% range), peak 0.14569 and maximum
adjacent-sample change 0.01859. The native mixer logged a buffer underrun during
device initialization; these tests do not certify underrun-free live VR playback.

The focused Unreal Audio tests cover per-frame updates without a listener,
immediate emitter movement, one startup per ignition, crank/run/stop transitions,
short-window idle consistency, throttle/load gain, callback continuity, clipping,
sample rates and invalid telemetry. A separate fixture drives the real powerplant
from ignition through idle, full throttle, returned idle and shutdown.

`engine-idle-throttle.wav` is a 40-second mono production-synth preview driven by
that powerplant: 0–10 s start/idle, 10–16 s throttle up, 16–23 s hold, 23–29 s
throttle down, 29–35 s idle, 35–40 s ignition off/coast. It excludes the recorded
starter and scene attenuation. `engine-transitions.wav` covers water acceleration,
cruise, reduced power, engine-off glide and stop in five-second sections.
These are generated listening previews, not microphone/headset captures.

Delivery: `D:/SeaplaneVR-Builds/engine-audio-worn-1/archive/Windows`. The Development
package passed the complete source/cooked/staged/archive comparison (51 archive
files, 3,217,973,171 bytes). Its normal packaged startup exited 0 and passed the
single explorer/aircraft and initial boarding-access checks. The captured frame
is the initial black fade, so it is not a scenery or rendered gameplay review.
Both existing PSVR2 launchers select this build. `gates/engine-audio-review/verification.json`
records the package, startup, previews, selectors and preserved pre-existing edits.
The H218 scene is retained; the concurrent H219 plant investigation made no asset
or map changes during the handoff. All audio-owned native processes are closed.

Automated checks cannot establish the user's preference for the sound or physical
headset listening acceptance. No flight campaign or scene/asset mutation is part
of this review.
