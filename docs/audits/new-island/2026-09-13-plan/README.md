# Second island planning checkpoint — 2026-09-13

Delivered a persistent feature [brief](../../../goals/NEW-ISLAND-PLAN.md),
[step-by-step runbook](../../../goals/NEW-ISLAND-RUNBOOK.md),
[continuation prompt](../../../goals/NEW-ISLAND-PROMPT.md) and live `NEW-ISLAND` block at the
top of [GAME-STATE](../../../goals/GAME-STATE.md). GAME-PLAN, GAME-RUNBOOK, CLAUDE and
NEXT-SESSION-PROMPT now point to them. The implementation is not started.

All seven user images are copied unchanged to
[the reference archive](../../../reference/new-island-2026-09-13/README.md). Its manifest
stores upload order, bytes and SHA256. Images 1–5 match the older archive; new images 6/7
match old 7/6. Existing reference evidence is preserved without renaming it.

## Evidence used

- Current GAME-STATE top checkpoint and `environment-continuation/2026-09-13-berth-ripples`:
  current packaged berth/ripples and verified home boarding/ramp/exit; a full current flight
  is still unproved. Do not promote historical test failures or successes to current results.
- `SeaplaneIslandLayout.h`: current home berth translation and shore-spawn constants.
- `FlightChaosJourneyPilot.h`: configured 50 m/s cruise, 38 m/s approach and 120 m cruise
  altitude. These are test settings, not observed current performance. The spacing remains
  a proposal pending telemetry; no real-world aircraft performance claims are made.
- `WaterSurfaceSubsystem.cpp`, `GeneratedWaterProvider.cpp`, `WaveRenderSnapshot.h`:
  current single provider, centimetre/metre conversion and lagoon-centre anchoring. Two-island
  water support requires inspection/validation; duplicating a level is not assumed sufficient.
- `DefaultEngine.ini`: production default map `L_IslandJourney_V1`, editor startup map
  `L_VRTemplateBaseline`. MCP's scene query returned an empty path, so loaded production
  identity was not verified.
- Serial read-only Unreal discovery and queries: `list_toolsets`, descriptions for builder,
  editor and scene tools, `SceneTools.get_current_level` → empty string,
  `EditorAppToolset.IsPIERunning` → true. No play state, camera, actor, asset, control or
  package was changed. No engine ownership was claimed.

## Scope and validation

This checkpoint changes documentation and reference copies only. It does not create island
geometry, edit C++, run a build, test a flight, change launchers or accept visuals/performance.
The saved verification receipt `verification.json` checks new-document links, seven reference
hashes/sizes, canonical continuation pointers, preserved historical document bodies and Git
whitespace. `observed-working-tree.json` records the pre-existing tracked dirty script/log
hashes at the planning checkpoint; no unrelated changes are included in the planning commit.

The next implementation action is NI-01, as stated in GAME-STATE. A compacted/fresh session
must read that block and inspect actual engine ownership before proceeding. Planning
completion is distinct from the requested playable island's completion.
