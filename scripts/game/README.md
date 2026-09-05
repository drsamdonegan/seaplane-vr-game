# scripts/game — the game pipeline (GAME-RUNBOOK track A)

The one command:

```
powershell -ExecutionPolicy Bypass -File scripts\game\run_gates.ps1
```

| file | what it does | needs the editor? |
|---|---|---|
| `env.json` | machine paths (engine, project, Blender, sibling repo). Edit here, never in a script | no |
| `env_check.ps1` | GAME-RUNBOOK §1.3 as assertions → `gates/env.json`. Reports any live `UnrealEditor*` process with its command line; never kills | no |
| `run_gates.ps1` | prints EVERY gate, writes `gates/latest.json`. Sections: ENV, BUILD + automation tests, LOOK, PERF, and the file-backed gates other steps produce. `-SkipBuild -SkipCapture -SkipPerf` to read existing evidence | only for the sections it runs |
| `required_tests.json` / `run_test_coverage.ps1` | 13 exact identities (10 editor, 3 client); builds and runs all contexts serially, then composes `gates/test_coverage.json`. Coverage completeness and product correctness are separate | yes |
| `null_modes.ps1` / `null_modes_selftest.ps1` | Explicit, isolated diagnostics for disabled, water hidden, vegetation hidden, rock unlit, flat water and kinematic physics. Exact config, scope, before/after effects and source bindings; diagnostic results cannot establish product acceptance | runtime only for actual proofs |
| `author_null_materials_mcp.ps1` / `.py` | Authors, compiles and saves four diagnostic material copies through Unreal MCP; preserves production material/map hashes and binds saved outputs | yes, full editor/MCP |
| `run_editor_tests.ps1` | editor-only inventory → `gates/editor_tests/editor.json` with source/build/report bindings | yes |
| `perf_probe.ps1` | emulated stereo (`-emulatestereo`, 2×2000×2040) on a 60 s path, CSV profiler → `perf/latest.json` via `perf_summarise.py`. `-Mode static\|sequence\|autofly`, `-Packaged` | yes (or the packaged exe) |
| `make_perf_actor.py` | puts a looping `LevelSequenceActor` (tag `gen:perf`) for `LS_IslandFlythrough` in `L_Island`; run once | yes |
| `shots.json` | the three graded framings on `L_Island` in metres, with per-shot FOV/focal. Keys are the names `tools/shot_stats.py` expects | no |
| `make_shot_specs.py` | `shots.json` → one `mkseq.py` spec per shot in `specs/` | no |
| `capture_shots.ps1` | renders the three framings through the **game** renderer (`-game` + AutomatedLevelSequenceCapture, as `tools/unreal_art/render.sh` does) → `renders/game/<shot>.png` + `_manifest.json`. `-BuildSequences` first time | yes |
| `run_flight_test.ps1` | launches exact client filters with separate owned `gates/client_tests/<key>.json` reports. Flight.Smoke, Input.Pass0Replay and Smoke.ChaosLifetime cannot substitute for one another | yes (`-game`) |
| `vr_pair_check.ps1` / `.py` | G-VR-0: `-emulatestereo` + `-StereoShot=<s>` (handled by `ASeaplaneFlightGameMode`) → one screenshot of both eyes → halves must be lit and differ → `gates/vr_pair.json` | yes (`-game`) |
| `make_input.py` | creates `IA_Pitch/Roll/Yaw/Throttle/Reset/EngineToggle/Recenter` and `IMC_Gamepad` (gamepad + keyboard) under `/Game/SeaplaneVR/Input`; the aircraft binds them by path | yes |
| `import_s21.py` | imports `exports/aircraft/S21_L0.fbx` (from `scripts/aircraft/build_s21.py`) one mesh per part; writes `gates/aircraft_import.json` with the part pivots | yes |
| `make_water_mpc.py` | creates `MPC_Water` (neutral in Pass 0) so the sea material and the C++ provider share one parameter set | yes |
| `autofly.json` | scripted-pilot keyframes for `-AutoFly` (perf loops) | no |

Every script that would launch Unreal **refuses while another `UnrealEditor*` process is alive** on
this machine — two editors on one project corrupt saves and skew timings, and a second agent has
been running `tools/unreal_art/grade.py` here concurrently. The refusal is a `SKIP` with a reason
in the gate table, never a silent absence.

Acceptance requires successful producer execution and fresh, bound reports. Exit code alone,
CSV presence or an old PNG cannot establish a pass. A complete coverage report may correctly
contain failed product tests. The [expanded checkpoint](../../docs/audits/2026-09-05-test-coverage-13.md)
records all 13 tests executed, with 12 passing and Flight.Smoke failing. The optional `-NoUba`
switch on `BuildEditor.ps1`, `run_test_coverage.ps1` and `run_gates.ps1` disables UBA detouring
for the measured local compiler fallback; UE 5.8 still uses its UBA executor backend.

Run null captures with `capture_shots.ps1 -DiagnosticMode water_hidden -Force` (or another
visual mode). Kinematic physics requires `perf_probe.ps1 -DiagnosticMode physics_kinematic
-Mode autofly -Frames 900`. These write unique runs under `diagnostics/null-modes/` and never
publish to canonical captures or `perf/latest.json`. The [diagnostic audit](../../docs/audits/2026-09-05-null-mode-diagnostics.md)
records actual proofs and their limits. `-AllowBusyGpu` can support a functional diagnostic;
its timing is not clean performance evidence. Reconcile the explicit scope inventory after
world changes before rebinding its level-audit hash.

Unreal is the only playable runtime. Use Blender MCP and Unreal MCP for asset/scene changes.
The project `SeaplaneBuilderTools` toolset exposes inspection and fixed world/aircraft builders;
discover and describe it through `Invoke-UnrealMcp.ps1`. World cleanup and build require
different editor processes and a matching cleanup receipt. Preserve a complete content backup
before imports that can replace existing packages; a map-only backup is insufficient.

Historical Pass 0 initialization order (GAME-RUNBOOK §2): `env_check` → `run_gates -SkipCapture -SkipPerf` (build + smoke
tests) → `make_perf_actor.py` + `perf_probe` (the denominator; record it in GAME-STATE) →
`capture_shots -BuildSequences` → `run_gates` (full) → the DECISIONS "honest baseline" entry.
