# Journey input candidate

`scripts/game/make_journey_input.py` authors twenty semantic actions, six contexts and
`/Game/SeaplaneVR/Input/Journey/DA_JourneyInput`. Its fixed Unreal MCP entrypoints are
`SeaplaneBuilderTools.make_journey_input` and `audit_journey_input`. Unreal MCP authoring
passed in PID 10540 on 2026-09-05. Fresh PID 37056 verified all mappings, modifiers,
triggers and config references; all 27 saved package hashes were unchanged. The first
unsaved attempt exposed the `InputLibrary` Python ScriptName and was discarded before
retry. Runtime input and physical controller tests remain pending.

The controller recipe suggests one complete set of implemented analog and button bindings
using the installed Oculus Touch key family. PSVR2 Sense must be tested through the actual
SteamVR/OpenXR interaction profile. [Epic's OpenXR input documentation](https://dev.epicgames.com/documentation/unreal-engine/openxr-input-in-unreal-engine)
explains runtime controller emulation and why partial bindings across several controller
profiles can leave actions unavailable. No physical Sense mapping is asserted here.

| Phase | Desktop development controls |
| --- | --- |
| Begin / resume / board / confirm seat | Release F, hold the mouse still, then press F |
| Walking | W/A/S/D, mouse look, Space jump |
| Flight | W/S pitch, A/D roll, Q/E rudder, Up/Down throttle |
| Engine / mooring / exit | I / M / X |
| Trim / seat adjustment / menu | PageUp/PageDown / Home / Escape |
| Reset from menu | Hold R for 1.5 seconds |

Gamepad bindings are in the same recipe. VR uses left stick movement, right stick snap turn,
analog grips/triggers and physical cockpit grabs; flight axes are available as a fallback.
Right-hand A toggles engine, left-hand X requests mooring, and right stick click requests exit.
These names identify the suggested interaction-profile buttons; the physical Sense labels
are recorded only after device testing.

The current source slice still needs behavior for trim and reset. Mooring is implemented
with berth, motion, socket and gangway guards, but has no player-loop acceptance yet. Teleport actions
are reserved assets with no bindings while smooth locomotion is the implemented path.
Use Left is reserved for future cockpit/UI interactions. Six contexts or twenty assets do
not mean twenty playable features. The canonical recipe records these limitations explicitly.

The explicit `-flat` journey camera is a desktop development path. It uses a conventional
mouse camera at an authored standing height, never reports HMD/controller tracking, and
retains collision, boarding, seat-follow, input ownership and focus recovery checks.
The ordinary PSVR2 path still requires actual tracking and floor calibration.
