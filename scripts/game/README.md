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
| `required_tests.json` / `run_test_coverage.ps1` | exact editor/client identities; builds and runs all contexts serially, then composes `gates/test_coverage.json`. Coverage completeness and product correctness are separate | yes |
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
contain failed product tests. See `docs/audits/2026-09-05-test-coverage.md` for the clean baseline.

Order of first use (GAME-RUNBOOK §2): `env_check` → `run_gates -SkipCapture -SkipPerf` (build + smoke
tests) → `make_perf_actor.py` + `perf_probe` (the denominator; record it in GAME-STATE) →
`capture_shots -BuildSequences` → `run_gates` (full) → the DECISIONS "honest baseline" entry.
