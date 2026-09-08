# PSVR2 physical cockpit — September 7, 2026

The [engine and control-feel update](PSVR2_ENGINE_AND_CONTROL_FEEL.md) adds a gentler stick centre and brief hand-motion smoothing while preserving full travel and these physical controls.

The later [automatic startup update](PSVR2_EASY_START.md) removes the initial
four-button release checklist described in historical startup evidence below.

This replaces the VR flight shortcuts described in the earlier
[flight-control follow-up](PSVR2_FLIGHT_CONTROLS.md). The user requested that all
aircraft commands come from cockpit hardware and selected a dedicated hand-operated
rudder lever beside the seat.

## Player controls

On shore, hold L2, aim the teleport arc and release L2 to move. Aim the right
controller at the plane and click R2 to board. These controls are unchanged.

In the cockpit, both hands have a selection pointer. Point at a labelled cockpit
switch and click that hand's front trigger (L2 or R2). You can also reach directly
to the switch. To hold a handle, point at it or reach for it and hold that hand's
grip button (L1 or R1). Move the hand to manipulate the selected handle. Either
hand can operate any handle; one handle cannot be owned by both hands at once.

| Cockpit hardware | Operation |
| --- | --- |
| RAMP | Click to raise/lower, with engine off, zero power and hands released. Existing clearance checks apply. |
| MOORING | Click to release or secure at the original berth. Existing berth/speed checks apply. |
| ENGINE | Click once to start. Wait for RUNNING and rising RPM; click again to stop. |
| THROTTLE | Grab and push forward for more power, pull back for less. Release to retain the setting. |
| FLIGHT STICK | Grab; pull/tilt back for nose up, forward for nose down, sideways for bank. Release to centre. |
| RUDDER | Grab the yellow lever beside the left thigh; move left/right to steer. Release to centre. |
| TRIM UP / TRIM DOWN | Point and hold the front trigger. Release or aim away to stop adjusting trim. |
| EXIT | Click when stopped, moored, engine off and the ramp lowered. |
| SEAT POSITION | With the plane stopped, moored and engine off, sit comfortably and click once to adjust. An unavailable adjustment leaves your view and controls unchanged. |

Raise the ramp, release the mooring, start the engine and wait for RUNNING. Advance
the throttle modestly and use the rudder lever to line up with clear water. Release
the throttle to retain taxi power, then use that hand for the rudder. Once aligned,
centre the rudder, advance the throttle and gently pull back on the flight stick
as speed builds. The live readout shows power, RPM, speed, rudder and which handle
each hand owns.

Controller thumbsticks and face buttons have no VR aircraft command. The cockpit
context and desktop flight context are not installed in seated VR. A second native
guard rejects old serialized/direct flight callbacks. Desktop keyboard diagnostics
remain available only through the explicit flat development mode. Pause/recovery
and on-shore movement remain separate from aircraft commands.

## Implementation and verification

The switches, labels and rudder lever are native runtime components attached to the
aircraft body. They add no collision shapes or forces and never weld into the hull.
Imported aircraft assets and the environment task's saved map are not rewritten.
Selection respects the cockpit query shell and world blockers; grip ownership and
commands are cleared on tracking/focus loss. A fresh physical release is still
required after context changes.

Evidence is under `logs/psvr2-physical-cockpit/` in the isolated playtest checkout.
`editor-build-6.log` passes. `tests-1/index.json` records 18 successful Journey,
prompt and controller-render checks. An additional saved-handle test caught an
oversized rudder selection box intercepting the throttle ray; its box now closely
fits the visible knob. `tests-3/index.json` records four successful focused reruns
after that fix, with no errors or warnings.

The tests drive controller poses through the native player into the production
input router and Chaos body: wrist/position stick input, retained physical throttle,
engine RPM/thrust/acceleration, actual rudder heading change, trim hold/release/aim
away and focus neutralization. Serialized Enhanced Input replay verifies that VR
flight shortcuts cannot command the aircraft. The render check reads the saved
production cockpit, verifies all switches and all three handles are selectable,
and verifies a world blocker stops selection. The cockpit, rudder and updated Sense
button-label renders were visually inspected.

## Playable build

Native controls are committed as `2822ec0f`. `package-1.log` records BUILD
SUCCESSFUL and exit 0. All 150 recorded source/config/shader/project inputs match
before and after packaging. Executable and container hashes are preserved in
`package-files.json`. The machine launcher selects:

`C:/Users/User/Desktop/seaplane-vr-playtest/tools/psvr2/.local/packages/physical-cockpit-1/Windows`

This archive retains the prior island and quieter audio. The environment task's
later grass and shore-rock checkpoints remain a separate asset handoff.

The interactive renderer started at 20:54 Sydney as PID 35944 (bootstrap 42860).
`headset-run-1/game.log` confirms seven switches, three handles, both labelled
Sense models and the active flight solver. It is waiting at the normal initial
grip/trigger release check. No late-update ensure or OpenXR swapchain error was
observed; the existing nonfatal visibility-mask fallback remains.

The 15-second SteamVR observer confirmed the correct SeaplaneVR scene process and
90 Hz display configuration, with median app GPU time 13.77 ms. The headset was
inactive during sampling: this is startup evidence, not a frame-rate or physical
controller acceptance pass. The packaged game remains open for the player.

The prior full-flight automation successfully took off and flew a circuit but failed
its landing deadline. This change does not alter flight forces or remove that known
failure. Physical PSVR2 acceptance of the new cockpit controls remains a user check.
