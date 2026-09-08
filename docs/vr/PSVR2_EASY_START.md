# PSVR2 automatic startup

The follow-up [floor-reset fix](PSVR2_FLOOR_RESET.md) addresses the false play-area setup message when SteamVR refreshes tracking as the headset wakes.

The initial four-button squeeze/release checklist is removed. Put on the headset
and turn on both controllers; initial shore entry opens automatically after 0.35
seconds of valid tracking, runtime focus, floor and input readiness. Looking around
does not restart this timer. No R2 confirmation is needed for initial entry.

This is a one-time startup transition. Later pauses and seated calibration still
require confirmation. Startup clears held inputs, preserves the tracked floor, checks
head clearance and never starts the engine or teleports the player.

The previous `headset-run-2/game.log` showed all four input channels receiving
presses and raw zero releases but no `SENSE_INPUT_ARMED` events. Release polling was
behind the combined tracking/focus gate, and the original startup prompt stayed
visible after readiness changed. Known, unflushed raw releases are now polled even
while tracking/focus is recovering. The wait screen reports the current missing
requirement instead of continuing to display the button checklist.

VR runtime focus is authoritative when the runtime supplies it. An inactive desktop
mirror/log window alone no longer blocks a focused VR session; runtimes without
VR focus still use application focus. The old log lacks readiness detail, so the
exact failed tracking/focus signal in that attempt cannot be established.

Evidence for this change is under `logs/psvr2-easy-start/` in the isolated playtest
checkout. `JOURNEY_READINESS` now records the individual tracking/focus flags, and
`JOURNEY_AUTO_START` records successful automatic entry. The physical cockpit
controls described in [the control guide](PSVR2_PHYSICAL_COCKPIT.md) are unchanged.

`editor-build-2.log` passes. `tests-1/index.json` records 17 successful focused
Journey/prompt checks; `tests-2/index.json` records four successful Sense reruns
after checking that explicit recovery also cancels initial automatic entry.
The new regression test exercises the actual player Tick with missing tracking
and a real raw R2 release, automatic shore entry with held commands, head
obstruction, interrupted readiness, and protection against auto-resuming later
pauses. No source aircraft assets or flight forces changed.

Native change: `350509d5`. `package-1.log` records BUILD SUCCESSFUL; all 152
recorded source/config/shader/project hashes match before and after packaging.
The machine launcher now selects `tools/psvr2/.local/packages/easy-start-1/Windows`.
Executable/container hashes are in `package-files.json`.

The replacement launched at 23:54 Sydney as renderer 38948, bootstrap 10152.
`headset-run-1/game.log` confirms the physical cockpit hardware, Sense models,
valid headset pose, input and floor. At startup, OpenXR session focus was absent
and controller poses were untracked. The SteamVR observer confirmed the correct
scene process but an inactive headset, with no dashboard visible. Consequently,
live automatic shore entry is still awaiting the user's active-headset check;
the startup observation is not proof of that physical transition or VR performance.
The existing nonfatal visibility-mask fallback remains; no late-update ensure or
swapchain error was observed. The replacement game is left running for the user.
