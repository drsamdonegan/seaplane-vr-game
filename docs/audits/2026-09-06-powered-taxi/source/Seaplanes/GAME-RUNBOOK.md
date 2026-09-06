# GAME-RUNBOOK — step by step, for the agent that implements the plan

*Revised 2026-09-05 for required shore-to-flight and style-led visual acceptance.
Companion to `GAME-PLAN.md` (the method, tracks and ladders) and `GAME-STATE.md` (the work
order). This file is the granular sequence: what to do, in what order, with which files and
commands, what to measure, what "done" is, and what to do when a step fails. It is written for
any coding agent — Claude, Codex or another — working from a terminal on this machine. Paste
§0's prompt to start; everything else is read from the repos.*

**Conventions used below**
- `S/` = `C:\Users\User\Desktop\Seaplanes`, `G/` = `C:\Users\User\Desktop\seaplane-vr-game`,
  `UE/` = `C:\Program Files\Epic Games\UE_5.8\Engine`, `PROJ` = `G/unreal/SeaplaneVR/SeaplaneVR.uproject`.
- Every step ends with **Verify** (the consequence you must see) and **Cap** (max cycles before
  parking). A "cycle" is one change → one build/capture/test → one measurement → one look.
- Code below is a *shape*, not a paste: confirm every engine signature against the installed
  5.8 headers under `UE/Source` before relying on it. Where a Python editor API was already
  probed by an earlier session, the runbook says so and names the file that recorded it.
- Nothing is hand-edited in `.umap`/`.uasset`. Config `.ini`/`.json` files are fine to edit.
- User scope confirmed 2026-09-05: Unreal is the only playable runtime; Blender is an asset
  authoring tool. Use Blender MCP and Unreal MCP for scene/asset changes. Inspect the loaded
  project/scene first; run reviewed deterministic source scripts through the MCP execution
  tool where appropriate, and save/compile explicitly. Keep builds, automated captures and
  runtime tests in the existing CLI harness. Discover Unreal tools with list_toolsets, then
  describe_toolset, then call_tool; serialize all Unreal operations under one engine owner.
  If a connector is unavailable, diagnose its local configuration and record the blocker;
  do not silently substitute another authoring transport.

---

## 0. The prompt to paste

```
Build the PSVR2 seaplane game described in docs/goals/GAME-PLAN.md, following
docs/goals/GAME-RUNBOOK.md step by step, until every required L3 gate, G-JOURNEY and
G-VISUAL passes in the current package and I have approved the PSVR2 journey and visuals. Work docs/goals/GAME-STATE.md item by item, pass by pass. Don't
stop between items.

Before touching anything, read in this order: CLAUDE.md (this repo AND
../seaplane-vr-game/CLAUDE.md), docs/TRAPS.md (the bold rules, then the last ~20 entries),
docs/goals/GAME-PLAN.md, docs/goals/GAME-RUNBOOK.md, docs/goals/GAME-STATE.md. The audits in
docs/goals/audits/ already measured both repos; do not re-derive them. For any element you
touch, read its docs/look/ file; for any runtime system, read its section of
../seaplane-vr-game/docs/PSVR2_UNREAL_IMPLEMENTATION_PLAN.md — that is the spec, the runbook is
the order.

Claim the ACTIVE line in GAME-STATE.md first (one agent per working tree). Then execute the
runbook's current pass, step by step: one change per cycle, verified by consequence (pixels, a
test result, a profile number) never by a readback; at most three cycles per step, then PARK
with the numbers and take the next; null test after two failed theories; if a number won't
move, measure the gate against the references; update GAME-STATE.md after EVERY step; commit
per step with its gate; every tunable through config; deterministic only; keep the
best-known-good and revert rather than chase. Blocked on me? Write it in BLOCKED with your
recommendation and take the next step — never wait.

At the end of each pass: run scripts\game\run_gates.ps1, tag pass-N in both repos, deliver
the three captures, the packaged build path, the perf numbers and the headset checklist. Stop
only when the mandatory journey, visual, runtime, device and reproducibility gates pass.
The seven photos are style/rough-shape references; choose island scale for quality and playability.
Parking permits another work pass; it never passes a required product outcome.
```

---

## 1. Session bootstrap (every session, ~10 minutes, no cap)

1. Read, in order: both `CLAUDE.md`, `S/docs/TRAPS.md` (bold rules + last 20 entries),
   `GAME-PLAN.md`, this file, `GAME-STATE.md`. Note the current pass and the first open step.
2. **Claim** the session: edit the `ACTIVE:` line of `GAME-STATE.md` to `<agent name> <ISO time>`.
   Check the prior owner's actual running state as well as the timestamp. A live owner keeps
   ownership; do not overlap engine calls or edit its files. If the prior session is confirmed
   idle/finished, record the handoff and preserve its dirty changes; a recent timestamp alone
   is not a request for another user approval. An uncertain/live claim requires coordination
   or a separate worktree.
3. **Environment check** — run `G/scripts/game/env_check.ps1` once it exists (P0.A1 creates
   it); until then, check by hand:
   - `git status` in both repos. A dirty tree you did not make is another agent's work: note it
     in the log, do not revert it, do not build on it without saying so.
   - No orphaned `UnrealEditor-Cmd.exe` (`tasklist | findstr UnrealEditor`). An orphan holds the
     project lock and **silently makes every level save return False**
     (`G/docs/ART_MATCH_GOAL.md`, Session 2). Kill only a process whose start time predates
     every live session; otherwise treat it as another agent's and wait.
   - `UE/Binaries/Win64/UnrealEditor.exe` exists; `PROJ` opens (`-run=pythonscript` on a
     no-op script returns without `LogPython: Error`).
   - Blender: locate `blender.exe` (`Get-ChildItem "C:\Program Files\Blender Foundation" -Recurse -Filter blender.exe`).
     Record the path in `G/scripts/game/env.json` — never hard-code it in a script.
   - `python -c "import numpy, PIL"`; `git lfs version`.
   - SteamVR is the OpenXR runtime: `HKLM:\SOFTWARE\Khronos\OpenXR\1\ActiveRuntime` ends in
     `steamxr_win64.json`. (It did on 2026-09-04.)
4. Open `GAME-STATE.md`'s queue and take the first open step of the current pass.

---

## 2. Pass 0 — the walking skeleton

Goal of the pass: a packaged Win64 VR build that boots into the island, moored, with a
box-plane you can fly with a gamepad, stereo cost measured, three honest captures graded.
**No art.** Items in order; each ≤ 3 cycles.

### P0.A1 — `scripts/game/run_gates.ps1` and `env_check.ps1` (the one command)

1. Create `G/scripts/game/`. Add `env.json` (`{"blender": "<path>", "ue": "<UE path>", "proj": "<PROJ>"}`)
   and `env_check.ps1` implementing §1.3 as assertions that print a table and write
   `G/gates/env.json`.
2. Write `run_gates.ps1`. Shape:
   ```powershell
   param([switch]$SkipBuild, [switch]$SkipCapture, [switch]$SkipPerf)
   $here = Split-Path -Parent $MyInvocation.MyCommand.Path; $G = Resolve-Path "$here\..\.."
   $gates = @()
   function Gate($name, $pass, $value, $need, $note) { $script:gates += [pscustomobject]@{gate=$name; pass=$pass; value=$value; need=$need; note=$note} }
   # 1. env
   & "$here\env_check.ps1"; Gate "ENV" ($LASTEXITCODE -eq 0) "" "" "see gates/env.json"
   # 2. build + smoke tests (existing BuildScripts; read their names first: Get-ChildItem unreal\SeaplaneVR\BuildScripts)
   if (-not $SkipBuild) { & "$G\unreal\SeaplaneVR\BuildScripts\RunTests.ps1"; <# parse the JSON report it writes; Gate per test #> }
   # 3. look: captures then shot_stats, parsed from its "--- gates ---" block, WHOLE list
   if (-not $SkipCapture) { & "$here\capture_shots.ps1" }
   $ss = & python "$G\..\Seaplanes\tools\shot_stats.py" --dir "$G\renders\game" 2>&1
   <# parse every line after '--- gates ---' into Gate(...) — never tail #>
   # 4. perf
   if (-not $SkipPerf) { & "$here\perf_probe.ps1"; <# read perf/latest.json, Gate against GAME-PLAN §5.K proxy budget #> }
   # 5. world / water / aircraft / flight / vr gates are automation tests; they arrive with their steps and are parsed from the same test report
   $gates | Format-Table -AutoSize | Out-String -Width 200 | Write-Output
   $gates | ConvertTo-Json -Depth 4 | Set-Content "$G\gates\latest.json" -Encoding utf8
   "FAILING: " + (($gates | Where-Object { -not $_.pass }).Count)
   ```
   Rules: print the whole table; never `exit 1` on a failing gate (the report is the evidence, not
   the exit code); a gate that cannot run reports `SKIP` with the reason, never silently absent
   (TRAPS: "a gate that cannot RUN").
3. **Verify:** `run_gates.ps1 -SkipCapture -SkipPerf` prints ENV + the 8 existing smoke tests
   and writes `gates/latest.json`. **Cap:** 2.

### P0.A2 — `perf_probe.ps1` (the denominator)

1. Create a Level Sequence `LS_Fly` that flies a camera a 60 s loop around the island and into
   the cove (start from `G/tools/unreal_art/spec_fly.json` + `mkseq.py`, which already build a
   sequence from a JSON pose spec). Put a `LevelSequenceActor` in `L_Island` with
   `auto_play = true` and tag `gen:perf` — added by script, not by hand.
2. `perf_probe.ps1`:
   ```powershell
   $exe = "$UE\Binaries\Win64\UnrealEditor.exe"   # -game mode; the packaged exe replaces this at P0.K1
   $args = @("$PROJ", "/Game/SeaplaneVR/Maps/L_Island", "-game", "-emulatestereo",
             "-ResX=4000", "-ResY=2040", "-windowed", "-novsync", "-nosound",
             "-csvCaptureFrames=5400", "-csvGpuStats", "-ExitAfterCsvProfiling", "-log")
   Start-Process -FilePath $exe -ArgumentList $args -Wait -NoNewWindow
   # newest CSV under unreal\SeaplaneVR\Saved\Profiling\CSV -> python summarise
   python "$here\perf_summarise.py" <csv> "$G\perf\latest.json"
   ```
   `perf_summarise.py` reads the CSV (columns include `FrameTime`, `GameThreadTime`,
   `RenderThreadTime`, `GPUTime`; confirm names in the header row), drops the first 300 frames
   (warm-up), and writes `{median, p95, p99}` per column plus `frames`, `resolution`,
   `emulated: true`, the git SHAs of both repos, and the level's actor count.
   `-emulatestereo` is verified present in 5.8 (`GameViewportClient.cpp:1599`); if
   `-ExitAfterCsvProfiling` is not honoured in 5.8, fall back to `-ExecCmds="csvprofile frames=5400"`
   plus a timed kill.
3. **Verify:** two consecutive runs agree within 10% on median GPU time; `perf/latest.json`
   exists. **Record the numbers in `GAME-STATE.md` (track K row).** **Cap:** 3.
   *Do not fix anything you see. This item is the measurement.*

### P0.A3 — `capture_shots.ps1` (honest captures)

1. Read `G/tools/unreal_art/render.sh` and `mkseq.py`: they already render through the real
   game renderer (`-game`) via a Level Sequence. Reuse that mechanism rather than the editor
   `HighResShot` path in `scripts/unity_bridge/render_shots.py` (which cannot exist at runtime).
2. `G/scripts/game/shots.json`: three shots keyed by the names `shot_stats.py` expects:
   ```json
   {"ue01-cove-from-water": {"pos_m": [-4, 24, 5],  "look_m": [0, 0, 2.5], "fov": 88, "ref": "ideal-02"},
    "ue02-island-from-sea": {"pos_m": [70, 230, 160], "look_m": [0, 20, 30], "fov": 68, "ref": "ideal-01"},
    "ue03-aerial-into-cove": {"pos_m": [-24, -12, 32], "look_m": [-4, 4, 0], "fov": 39, "ref": "ideal-04"}}
   ```
   The poses are `ART_MATCH_GOAL.md`'s REF_C/REF_A/REF_E, which are the same images as the ideal
   frames (SHA-256 verified 2026-09-04). FOVs are starting values; bracket each with
   `tools/compare_to_ideal.py` once and record the winner. Frame size 1920×1080.
3. `capture_shots.ps1` builds one sequence with three camera cuts from `shots.json`, renders at
   the project's runtime settings (MSAA 4×, no TAA, no auto-exposure — assert these in the
   render preset; a preset that quietly turns on TAA invalidates the captures), and writes
   `G/renders/game/<name>.png`. It refuses to overwrite a capture newer than the last content
   change unless `-Force` (stale-capture discipline).
4. Run `python S/tools/shot_stats.py --dir G/renders/game`. Read the whole list.
5. Write the DECISIONS entry "honest baseline, 2026-09-xx": the full gate list on these
   captures, unchanged thresholds. Expect it to be worse than the stills' 8 failures.
6. **Verify:** three PNGs with fresh mtimes; `shot_stats.py` runs on them; the baseline is in
   DECISIONS. **Cap:** 3.

### P0.B1 — the Blender pipeline on this host

1. In Git Bash: `export SEAPLANE_BLENDER_BIN="<from env.json>"; export SEAPLANE_PYTHON_BIN=python; export MSYS_NO_PATHCONV=1`
   then `bash scripts/40_runtime_export.sh` (it assembles from the current final NPZs;
   `--geo` regenerates them first — do not use `--geo` in Pass 0).
2. Expected output: `G/artifacts/island/island-<buildid>/` with `manifest.json`, `SHA256SUMS`,
   `geometry/Island_Sectors.fbx`, collision FBXs, `foliage/*.csv`, `materials/material_spec.json`,
   `QUALITY_REPORT.md`. `python scripts/validate_runtime_bundle.py <dir>` passes.
3. Failure modes to expect: `python3` not found (shim via the env var), macOS Blender path
   (env var), `bpy` version drift on Blender 5.2 (patch the failing call, minimally, in
   `scripts/lib/`), missing scipy (the scripts hand-roll morphology for that reason).
4. **Verify:** build ID printed and recorded in `GAME-STATE.md`; validator passes. **Cap:** 3.
   **Fallback:** use the committed `artifacts/island/island-6a94452fb58f8072` (it is on disk and
   hashed); park "pipeline on Windows" as Pass 1's first B item.

### P0.B2 — `rebuild_world.ps1` → `L_Island` as an output

1. Read `G/exports/import_island_unreal.py` (the existing G4 importer) and
   `G/docs/vr/DECISIONS.md` D-008/D-011 (metres→cm exactly once; Blender-Y→Unreal-Y for CSV
   foliage; hidden `COLQ_*`/`COLV_*` actors, complex-as-simple). The importer is the starting
   point; the work is making it idempotent and complete.
2. Write `G/scripts/game/build_island_level.py` (runs under `run_ue.ps1`-style commandlet;
   `-NullRHI` is fine for building):
   - open or create `/Game/SeaplaneVR/Maps/L_Island`; delete every actor whose tag starts
     `gen:`; **never delete an untagged actor** (another pipeline's work) — instead log it and
     set `hidden=True` on anything that would double-render (the T3 mesh, old surf variants).
   - import the bundle's render sectors through Interchange with *generate lightmap UVs = on*,
     *combine = off*, into `/Game/Generated/Island/Sectors/`; tag `gen:sector`. Use the sectors
     as render geometry in Pass 0 (LOD0 only). Collision: import `COLQ_*`/`COLV_*` from the
     bundle (they are decimations of the same sectors — "collision from the same geometry" is
     satisfied by construction); hidden, complex-as-simple, tagged `gen:colq` / `gen:colv`.
     Set the render sectors' own collision to *no collision* so traces hit only COLQ/COLV.
   - foliage: the bundle CSVs → HISM via the existing `BP_VegHISM` route
     (`tools/unreal_art/apply_scatter.py`; read its header — set component properties AFTER
     `add_instances`, the reverse silently drops 45 of 49 batches). Tag `gen:veg`.
   - sea: an engine plane at z = 0 scaled to 20 km with `MI_Water_Island`, tag `gen:sea`;
     a deep plane at −45 m with `MI_DeepOcean` (already exists; `ART_MATCH_GOAL.md` Session 4).
   - lights/sky/PPV: created by `apply_lighting.py` (P0.C1), not here.
   - save with all three save calls and **verify the save** by reopening the level and counting
     `gen:` actors (a `save_current_level()` that returns True has lied before).
   - write `G/gates/world_build.json`: actor counts by tag, bundle build ID, sector count.
   - the `.umap` may be dirty from other agents' hand edits (`ART_MATCH_GOAL.md` guardrails):
     back it up to `G/backups/<date>/L_Island.umap` before the first run.
3. `rebuild_world.ps1` = `run_ue.ps1 -Script scripts/game/build_island_level.py`, then a second
   run, then `python scripts/game/level_diff.py` comparing the two `world_build.json` actor
   lists (name, class, transform, mesh path) → must be identical.
4. `Config/DefaultEngine.ini`: `GameDefaultMap=/Game/SeaplaneVR/Maps/L_Island` for Pass 0
   (the empty `L_Boot` indirection is Pass 1's J item). Keep `EditorStartupMap` as is.
5. **G-WORLD-0 — collision agreement test** (C++ automation, `Source/SeaplaneVRTests/Private/World/CollisionAgreementTest.cpp`):
   load `L_Island`; for 2,000 XY points on a grid over the island footprint (read the bounds
   from `world_build.json`, or from the bundle manifest), trace straight down from z = +400 m
   twice — once against the render sectors' complex collision (enable it temporarily in the test
   via `ECollisionEnabled::QueryOnly` on the sector components), once against the `COLQ`
   actors — and record `|dz|`. Assert p95 ≤ 0.25 m and max ≤ 1.0 m; write the histogram to
   `gates/world_collision.json`. Python line traces are unusable here (5.8's Python `HitResult`
   exposes no impact point; `ART_MATCH_GOAL.md` Session 2), which is why this is C++.
6. **Verify:** run-twice diff empty; G-WORLD-0 passes; `capture_shots.ps1` shows the island
   (not black, not doubled). **Cap:** 3 for the importer, 2 for the test.

### P0.C1 — one sun

1. `G/scripts/game/game_tunables.json` (every light value lives here):
   ```json
   {"sun": {"bearing_deg": 0, "elevation_deg": 58, "intensity_lux": 10.0, "temperature_k": 5800,
            "cascades": 3, "shadow_distance_m": 1200, "csm_resolution": 2048},
    "skylight": {"intensity": 1.0, "real_time_capture": false},
    "exposure": {"mode": "manual", "ev100": 13.5},
    "fog": {"density": 0.002, "start_distance_m": 1500},
    "_sun_convention": "sun_math.py: yaw = bearing + 90, pitch = -elevation; bearing = where the light comes FROM"}
   ```
   Start `bearing`/`elevation` from `G/tools/unreal_art/g_final.json` (the last grade that
   matched the references' means) and then choose the bearing for the cove: from the
   `ue01-cove-from-water` pose, the reference (ideal-02) has its **left** wall sunlit and the
   right in shade — pick the bearing that reproduces that, record it, and never move it again.
2. `apply_lighting.py` (editor script): find-or-create `Sun` (DirectionalLight, Stationary),
   `Sky` (SkyLight, Stationary, cubemap capture once at build), `SkyDome` (whatever
   `ART_MATCH_GOAL.md` says renders — `ENV_SkySphere` with `MI_Sky_Island`; the
   `SM_Island_SkyDome` is broken geometry, do not revive it), `PPV_Game` (unbound, manual
   exposure, no auto-exposure, no vignette, no motion blur, no bloom above 0.2) — all tagged
   `gen:light`; delete any `BounceFill`, `CoveFill`, second directional light, and any
   `PPV_*Cinematic` per-shot volume. Rotation via `scripts/unity_bridge/sun_math.py`
   (`rotator_parts`) — import it, do not copy the formula.
3. The limestone emissive bounce lives in `scripts/unity_bridge` materials which `L_Island` does
   not use; confirm `MI_Rock_Island`'s parent has no emissive term (`cmp_materials.py`/
   `check_hism_mats.py` can read parameters; `Material.expressions` is deprecated in 5.8 Python,
   so inspect by parameter names, not graph walking).
4. Re-run `capture_shots.ps1` + `shot_stats.py`. Write the DECISIONS entry: the sun chosen and
   why, the gate list under it, which aerial gates lost their key light (those are re-paired
   against the reference *under this sun* in Pass 1 C — a DECISIONS entry with reference
   measurements, never a threshold edit).
5. **Verify:** one directional light in the level (`world_build.json` counts it); captures
   change consistently with the bearing (the lit wall side flips when you flip it — do this
   once, deliberately, as the readback-vs-consequence check); DECISIONS entry written. **Cap:** 3.

### P0.E1 — `IWaterSurfaceProvider`, flat

1. C++ in `Source/SeaplaneVR/Public/Water/`:
   ```cpp
   UINTERFACE(MinimalAPI, Blueprintable) class UWaterSurfaceProvider : public UInterface { GENERATED_BODY() };
   class IWaterSurfaceProvider { GENERATED_BODY() public:
     // XY in world cm, Time in seconds; returns surface Z (cm), unit normal, surface velocity (cm/s)
     virtual void SampleSurface(const FVector2D& XY, float Time, float& OutZ, FVector& OutNormal, FVector& OutVelocity) const = 0; };
   UCLASS() class UWaterSurfaceSubsystem : public UWorldSubsystem { GENERATED_BODY() public:
     const IWaterSurfaceProvider* GetProvider() const; void SetProvider(TScriptInterface<IWaterSurfaceProvider>); /* default: flat z=0 */ };
   UCLASS() class UFlatWaterProvider : public UObject, public IWaterSurfaceProvider { /* Z=0, N=Up, V=0 */ };
   ```
2. `MPC_Water` (MaterialParameterCollection, created by `apply_lighting.py` or a small
   `make_water_mpc.py`): `WaveAmplitude`, `WaveLength`, `WaveSpeed`, `WaveDir`, `Time` — all
   zero/neutral in Pass 0. The sea material reads them (no visible effect yet). The binding
   exists so Pass 1's Gerstner lands in one place.
3. Test `SeaplaneVR.Water.FlatProvider` (automation): 10 points → Z = 0, N = (0,0,1).
4. **Verify:** test green in `RunTests.ps1`'s report; `run_gates.ps1` shows it. **Cap:** 2.

### P0.G1 — the box S.21

1. `G/scripts/aircraft/s21_params.json` — the single source for dimensions and masses:
   ```json
   {"span_m": 10.5, "length_m": 8.2, "wing_chord_m": 1.7, "wing_height_m": 1.35, "hull": {"w": 1.2, "h": 1.4},
    "float_offset_m": 4.4, "engine_height_m": 2.1, "mass_kg": 1400, "cg_m": [0.3, 0, 0.55],
    "seat_m": [0.9, 0, 0.9], "prop_m": [-0.9, 0, 2.1],
    "ailerons": {"span_frac": 0.35, "chord_frac": 0.25}, "elevator": {"chord_frac": 0.4}, "rudder": {"chord_frac": 0.4}}
   ```
2. `G/scripts/aircraft/build_s21.py` (run with `blender -b --python build_s21.py -- s21_params.json out.fbx`):
   primitives only in Pass 0 — hull box, wing slab, six strut cylinders, nacelle cylinder,
   two float boxes, fin + stabiliser slabs, `PropHub` (a thin disc, origin at the hub, spin axis
   = local +X), `AileronL`/`AileronR`/`Elevator`/`Rudder` (boxes whose **origin is on the hinge
   line**), `Seat`, `Panel`, `Stick`, `Throttle`, `Windscreen` (small boxes), and empties named
   `SOCKET_Seat`, `SOCKET_Prop`, `SOCKET_Exhaust`, `SOCKET_Stick`, `SOCKET_Throttle`, plus
   `UCX_Hull`, `UCX_Wing`, `UCX_FloatL`, `UCX_FloatR` collision boxes (the FBX `UCX_` convention
   imports as simple collision). All objects parented to `S21_Root`; X forward, Z up; metres.
   Export FBX with `axis_forward='X', axis_up='Z', apply_unit_scale=True` and a fixed seed for
   anything random (there should be nothing random).
3. `G/scripts/game/import_s21.py` (editor): import to `/Game/SeaplaneVR/Aircraft/S21/` with
   *combine meshes off* — one static mesh per part, so hinged parts and the prop hub are their
   own components; `UCX_*` boxes become simple collision by the FBX convention. **Sockets and
   probes are NOT FBX sockets**: `build_s21.py` writes every part's pivot to
   `exports/aircraft/S21_L0.json → origins_m`, and the import script copies that into
   `gates/aircraft_import.json`; the aircraft actor (P0.H1) attaches each part component at its
   `origins_m` offset and rotates hinged parts about it. Gate: every required part imported,
   **wing extent 1050 uu ± 1%**. (Done 2026-09-04 for the Blender half: 44 objects, span
   10.500 m, deterministic FBX; the import waits for a free editor.)
4. **Verify:** `gates/aircraft_import.json` lists every required node and socket; bounds match
   `s21_params.json` within 1%; the asset is red. **Cap:** 3.

### P0.H1 — `ASeaplaneAircraft` flies (simple model)

1. Names from the spec §13 file map. Create in `Source/SeaplaneVR/`:
   - `Public/Flight/SeaplaneAircraft.h` — `APawn`; root `UStaticMeshComponent Hull` (simulate
     physics, mass override from the data asset, `bEnableGravity`), child mesh components for
     `PropHub`, the four control surfaces, cockpit parts (attached at the sockets).
   - `Public/Flight/SeaplaneFlightModelComponent.h` — registers `AddCustomPhysics` on the hull's
     `FBodyInstance` (the exact pattern the regression probe proves:
     `SeaplaneChaosRegressionProbe.cpp` `RegisterForSubsteps`); every substep computes ONE
     total force and ONE total torque from: thrust (`Throttle × Tmax`, body +X), lift
     (`0.5·ρ·V²·S·CL(α)`, CL linear 5.0/rad clamped ±1.4, on the wing), drag
     (`0.5·ρ·V²·S·(CD0 + k·CL²)`), damping/stability moments (pitch: `Cm_α·α` restoring + `Cm_q`;
     roll: `Cl_p`; yaw: `Cn_β` weathervane + `Cn_r`), control moments (`input × q × S × b × C`).
     SI internally; convert cm↔m at the boundary exactly once (D-008).
   - `Public/Water/SeaplaneHydrodynamicsComponent.h` — Pass 0 version: four probes (bow, stern,
     float L, float R) at body offsets; per probe, depth `d = Zwater(xy) − Zprobe` from the
     provider; if `d > 0`: up-force `ρw·g·Vprobe·clamp(d/hprobe, 0, 1)` at the probe, vertical
     damping `−c·vz`, and a linear water drag on the hull when any probe is wet. Tunables in
     the data asset.
   - `Public/Flight/SeaplaneAircraftDataAsset.h` — `UPrimaryDataAsset` with every number above;
     `G/scripts/aircraft/make_data_asset.py` writes `DA_S21` from `s21_params.json` +
     `s21_flight.json` (never edit the asset by hand).
   - `Public/Flight/FlightInputRouterComponent.h` — maps Enhanced Input to normalised
     pitch/roll/yaw/throttle; `IA_Reset` teleports to the mooring transform with zero velocity;
     `IA_EngineToggle`.
   - Input assets by script (`G/scripts/game/make_input.py`): `IA_Pitch/Roll/Yaw` (Axis1D),
     `IA_Throttle` (Axis1D), `IA_Reset`, `IA_EngineToggle`, `IA_Recenter` (Bool);
     `IMC_Gamepad` mapping left stick → pitch/roll, triggers → throttle up/down, bumpers → yaw,
     Y → reset. Creatable via `AssetTools.create_asset` with `InputActionFactory` /
     `InputMappingContextFactory`; mappings via `InputMappingContext.map_key`. Use the spec's
     §10 action names exactly.
   - `ASeaplaneVRGameModeBase`: `DefaultPawnClass = ASeaplaneAircraft`; spawn at
     `game_tunables.json → mooring` (a transform in world cm derived from the bundle's pier: the
     seaplane sits ~15 m off the pier end, heading out; record it). **Decision D-G10 (record in
     GAME-PLAN §2):** the Pass 0 player pawn is an aircraft-owned diagnostic scaffold;
     P1.I must migrate to persistent AVRExplorerCharacter and required boarding.
2. `L_FlightTest` (currently an 8 KB stub): script-populate with a flat water plane, the flat
   provider, one light — the flight tests run here (fast) and on `L_Island` (real).
3. **G-FLIGHT-0** (`Source/SeaplaneVRTests/Private/Flight/FlightSmokeTest.cpp`, latent
   automation): spawn the aircraft on `L_FlightTest`; script inputs (`USeaplaneScriptedPilot`,
   a component reading `(t, pitch, roll, yaw, throttle)` keyframes from JSON — reused by
   P0.K1 and every later flight gate): throttle 1.0 from t=0, pitch −0.3 from t=15; assert by
   t=60: speed ≥ 40 m/s and altitude ≥ 100 m reached; throttle 0 at t=60, pitch 0.1; assert
   z < 2 m by t=180 and z > −3 m always; assert no NaN in position/velocity every frame.
   Write the trajectory to `gates/flight_smoke.csv`.
4. **Verify:** G-FLIGHT-0 green; PIE with a gamepad: it floats, taxis, lifts off, can be
   crashed, resets. **Cap:** 3 (the model is crude on purpose; do not tune it here).

### P0.I1 — seated VR pawn

1. On `ASeaplaneAircraft`: `UCameraComponent VRCamera` attached at `SOCKET_Seat`,
   `bLockToHmd = true`, `bUsePawnControlRotation = false`; two `UMotionControllerComponent`s
   with a 3 cm sphere each (Pass 0 hands); on `BeginPlay`: `SetTrackingOrigin(Eye)` for a seated
   experience, add `IMC_Gamepad` to the `UEnhancedInputLocalPlayerSubsystem`; `IA_Recenter` →
   `ResetOrientationAndPosition`. Near clip 5 uu is already set (cockpit geometry is close).
2. **G-VR-0** (`scripts/game/vr_pair_check.ps1` + `vr_pair_check.py`): launch
   `-game -emulatestereo -ResX=2000 -ResY=1020 -windowed`, `-ExecCmds="HighResShot 2000x1020"`
   after a 5 s delay (or a `USeaplaneScriptedPilot` keyframe that requests the screenshot);
   split the image in halves; assert both halves have mean luma > 10 and mean |L−R| > 2.
3. **Verify:** G-VR-0 green; the packaged build (P0.J1) launches with `bStartInVR` and, with no
   HMD present, falls back to the flat cockpit camera without crashing (log shows the OpenXR
   session failure handled). **Cap:** 3.

### P0.J1 — package and launch

1. List `G/unreal/SeaplaneVR/BuildScripts/` and use the existing package script (the G1 gate
   used it; `ProveG1.ps1` chains it). Add `L_Island` and `L_FlightTest` to `+MapsToCook` if absent.
2. `G/scripts/game/launch.ps1 [-Flat]`: runs the packaged exe with `-log`; `-Flat` adds `-nohmd`.
3. Boot: the game mode spawns the aircraft moored, engine off, camera at the seat.
4. **Verify:** the packaged exe boots to the cove in under 60 s, the smoke tests pass in the
   packaged run (`RunPackagedTests.ps1`), `launch.ps1 -Flat` shows the cockpit view. **Cap:** 3.

### P0.K1 — perf on the real build

1. `perf_probe.ps1 -Packaged`: same as P0.A2 but launches the packaged exe with `-AutoFly`
   (the scripted pilot flying a 60 s loop: takeoff, climb, one circuit of the island, descent
   into the cove approach) instead of the camera sequence.
2. Record medians/p95/p99 in `GAME-STATE.md` next to the P0.A2 numbers. Open an Insights trace
   (`-trace=cpu,gpu,frame -tracefile=G/perf/pass0.utrace`) and name the single largest GPU cost
   (expect: water translucency, foliage, or the 3.4 M-triangle sectors with no LODs).
3. **Verify:** numbers exist and reproduce within 10%; the top offender is written as Pass 1
   K's first item. **Cap:** 2. Do not fix anything.

### P0.D1 / P0.F1 — what survived

1. `G/scripts/game/audit_level.py` run under the **full editor** (`UnrealEditor.exe -ExecCmds="py ..."`,
   not the commandlet — material statistics return zero under `-NullRHI`; `materials_result.json`
   proved it): for every material in the level, `MaterialEditingLibrary.get_statistics` →
   instruction count, sampler count; for every HISM, `bUsedWithInstancedStaticMeshes` on its
   materials (False renders default grey — `ART_MATCH_GOAL.md` Session 3), instance count,
   cull distances, LOD count. Write `gates/level_audit.json`; copy the tables into the state file.
2. **Verify:** the tables exist; nothing renders grey in the captures. **Cap:** 1. No art.

### Pass 0 exit

1. `run_gates.ps1` (full). Read the whole list. Nothing is tuned to pass here.
2. Commit the rebuilt content through LFS (D-G9): `git add unreal/SeaplaneVR/Content/Generated
   unreal/SeaplaneVR/Content/SeaplaneVR`; tag `pass-0` in both repos.
3. Fill the **Headset checklist — Pass 0** section of `GAME-STATE.md` with the exact build path,
   `launch.ps1` invocation, and the six questions from GAME-PLAN §9. Deliver the three captures
   and the perf JSON to the user. Raise `CURRENT PASS` to 1 and write the Pass 1 queue (§3).
4. Continue immediately with Pass 1; the user's checklist answers arrive whenever they arrive.

---

## 3. Pass 1 — everything works (L1)

Refill the queue from GAME-PLAN §5's L1 rows in track order. The steps below are the ones with
enough engineering in them to need a recipe; short items are just the ladder row.

### P1.A — harness to L1

Preserve recovery commit 2acfb6c; do not redo or discard the implementation session's work.
Each independently testable sub-item retains a three-cycle cap and a negative control.

1. Level-material audit recovery is complete at 2acfb6c: level-reachable preload, full native
   used-material enumeration, domain-aware statistics and content-root coverage. Its refreshed
   source/DLL bindings and 19/19 integrity checks pass; surfaces 7/7 and foliage 11/11.
   Preserve this evidence. Rebuild and repeat the focused native bridge test and serial
   D3D11/SM5 audit only if its bound source changes during remaining work.
2. Exact coverage uses the current required_tests.json inventory:24 editor/common
   identities plus3 legacy client tests. required_client_campaigns.json separately requires
   ChaosJourney, ClientBoarding and ClientGangway; an unimplemented/missing adapter remains
   UNVERIFIED and cannot be hidden by the legacy coverage result. The old10-identity
   checkpoint was historical. Preserve separate producer-owned evidence. Commands from G:

   ```powershell
   & scripts/game/run_test_coverage.ps1 -TimeoutSec 900
   & scripts/game/run_gates.ps1 -SkipBuild -SkipCapture -SkipPerf
   ```

   The coverage orchestrator reads env.json, builds (clean when prior provenance is absent
   or stale), then launches editor and client tests serially. required_tests.json owns exact
   identities/contexts. Outputs are gates/editor_tests/editor.json and separate
   gates/client_tests/{flight_smoke,input_pass0_replay,smoke_chaos_lifetime}.json, composed
   into gates/test_coverage.json. The consumer command above does not replace a full suite.
   Archive reports/logs/trajectory before later source or binary changes; the checkpoint is
   G/docs/audits/2026-09-05-test-coverage.md. Flight is currently expected to fail.
   Negative controls: omitted Flight.Smoke, zero/partial test inventory, replay presented as
   flight, stale index and failed child launch must all prevent acceptance. Missing planned
   tests remain UNVERIFIED; adding any number of unrelated passing tests cannot fill the gap.
3. Fix capture invocation and freshness: isolated child process, native exit, fresh successful
   manifest, exact expected PNG identities/hashes and current map, reachable content,
   scripts/config/sequence bindings. LOOK.capture_age must compare against those inputs,
   not print an unconditional PASS. A refused capture with old PNGs must fail closed.
   Keep old images as labelled diagnostics. The existing capture command is
   `& scripts/game/capture_shots.ps1`; --expect-manifest in shot_stats is a planned addition,
   not an existing supported flag.
4. Config-driven null modes are implemented and exercised at the 2026-09-05 11:40 checkpoint.
   `capture_shots.ps1 -DiagnosticMode <disabled|water_hidden|vegetation_hidden|rock_unlit|flat_water>
   -Force` produces isolated three-shot evidence. `perf_probe.ps1 -DiagnosticMode physics_kinematic
   -Mode autofly -Frames 900` exercises the aircraft mode. All five visual sets and the kinematic
   functional proof completed; see G/docs/audits/2026-09-05-null-mode-diagnostics.md. The physics
   proof used the explicit busy-GPU diagnostic option after a guarded refusal; its timings are
   not performance acceptance. Preserve exact before/after scope checks, source/config hashes,
   immutable request IDs and diagnostic-only outputs. Reconcile scope after world changes;
   changing only a scope-audit hash does not make historical run bindings current.
5. Time the complete suite and retain the <=30 minute target. Run Unreal editor/game calls
   serially on this checkout/host; do not parallelize competing captures and tests. Parallel
   host-only analysis is fine after capture. Park measured excess and optimize bounded stages.
6. Add G-VISUAL review records and G-JOURNEY's explicit UNVERIFIED status until P1.I/J implement
   them. Preserve all historical look-gauge results unchanged. Report test readiness, actual
   correctness and product acceptance separately. A working harness may correctly report red.

Verify: full inventory, positive/negative controls, source-bound captures and the whole report;
no skipped required gate appears green. After three cycles on one defect, park with evidence and
advance to the next independent sub-item/track. Reopen at the next sweep with its inherited cause.

---

### P1.B — world to L1
1. **LODs.** Two routes, pick by measurement: (a) Blender decimation per sector into
   `_LOD1/2/3` at 0.5/0.25/0.1 inside `40_runtime_export.sh` (preferred — deterministic and in
   the bundle); (b) UE auto-LOD via `StaticMeshEditorSubsystem.set_lods(mesh, StaticMeshReductionOptions)`
   in `build_island_level.py`. Screen sizes 1.0/0.5/0.25/0.12 to start; record the switch
   distances a 90 s flythrough actually hits. Gate: triangle count in each graded framing
   (`stat RHI` readout captured by the perf probe) ≤ the budget K sets.
2. **Navigability.** From the bundle's seabed geometry: sample depth along the channel
   centreline; assert ≥ 6 m; export `takeoff_lane` (start, heading, length) and `mooring`,
   `jetty_end`, `beach_spawn` transforms into `artifacts/.../manifest.json` (extend
   `runtime_bundle.py`) and read them in `game_tunables.json` — scalars in config, transforms in
   the manifest.
   Also validate a continuous beach → pier → boarding entry/exit route and docked reachable
   aircraft. The old 15 m offshore mooring is a diagnostic placement, not a boarding solution.
   Record aircraft wingspan/draft, turns, departure width/length, obstacle climb and abort margin.
   The 360 m inlet is not automatically sufficient for a <=450 m takeoff envelope. Enlarge or
   reshape the lagoon/exit as needed; style references do not constrain metres.
3. Retire the ghosts: the T3 mesh and G0 sectors no longer coexist — the bundle's sectors (now
   with LODs and, in Pass 2, the cavity channel) are the only island. Hide-then-delete across
   two passes, never delete first.

### Visual review during P1.C–G

Use the seven photographs as style/rough-shape references and the dated style rubric.
Work the beach/pier/lagoon/cockpit/departure views during each track sweep, with an exterior
and aerial context view. Preserve current-map hashes; inspect stills and moving stereo.
Priority defects from the audit: floating/unnatural trees, repeated cliff texture, pale
water, plain shore/jetty and proxy cockpit. Do not trade off required playability to copy an
image. Record raw old gauge output separately; no numeric threshold is changed in this revision.
Before using absolute shader instruction caps to steer art, calibrate the same material domain,
renderer/permutation against a minimal material and correlate with measured GPU cost.

### P1.C — light to L1: the bake
1. Preconditions (all scripted in `prep_bake.py`; the earlier attempt's `prep_bake.py` /
   `do_bake.py` in `tools/unreal_art/` are the record of what went wrong): sectors Static with
   lightmap UVs at a resolution that gives ≥ 4 texels/m on cliff faces (compute per sector from
   its surface area — the 15 k-triangle proxy failed for texel density, not for Lightmass);
   `Sun` and `Sky` Stationary; foliage Movable (or Static with a volumetric lightmap density that
   the budget allows); water excluded from lightmaps; **the GUI editor closed** (it holds
   `L_Island_BuiltData.uasset`).
2. Bake headless: `UnrealEditor-Cmd.exe PROJ -run=ResavePackages -BuildLighting -Quality=Medium
   -Map=/Game/SeaplaneVR/Maps/L_Island -AllowCommandletRendering -unattended`. If GPU Lightmass
   is wanted (needs DX12 + DXR, i.e. the driver update the user was asked for), run it in the
   editor via a Python `-ExecCmds` script instead; CPU Lightmass is the fallback and is fine
   for a fixed sun.
3. Measure on the cove capture: `wall_shade` luma band, wall pair ratio, frame contrast 4:1–9:1.
   The re-pairing of aerial gates that lost their key light happens here, as a DECISIONS entry
   with the reference measured under the same geometry (ideal-01's lit/shade sides swap; the
   thresholds are then read from the reference's *own* corresponding sides, not lowered).
4. Cascades: 3 at 2048, distance sized so the island has shadow at the flight ceiling; measure
   the shadow cost in the perf probe with cascades 2/3/4 once and record.
5. **Cap 3.** Fallback if the bake is unusable after three cycles: park; L1 light = sun +
   skylight + the cavity vertex-alpha AO already in the mesh (`gen_island_hi.py` packs it).

### P1.D — surfaces to L1
1. Limestone: start from `MI_Rock_Island`'s parent (`build_rock.py`) and the karst/bedding
   generators (`scripts/unity_bridge/gen_textures.py`, retuned in the last week) — bring the
   bible's courses (0.5–3 m, hard tonal steps, warm-cream lit / grey shade) and the cavity
   multiply into ONE material `M_Limestone_Game` built by `scripts/game/materials/build_limestone.py`,
   **world-space triplanar** so bedding stays horizontal regardless of UVs. Instruction cap 150,
   samplers ≤ 5; read the count from the level audit.
2. Sand and seabed: dry/wet bands from world Z (waterline z = 0 ± swash), seabed mottle;
   `T_Sand_Grain_D` finally sampled. Jetty and tent: real materials on merged meshes (the
   bundle's `Lagoon_Props.fbx`).
3. Gates: rule-1 warmth (lit rock R−G ≥ 1.0), rule-9 as re-paired, banding < 0.30, props
   readable at the cove framing by inspection.

### P1.E — water to L1: Gerstner in two places
1. `UGerstnerWaterProvider` (C++): N = 4 waves, parameters (amplitude, wavelength, speed,
   direction, steepness) seeded from `game_tunables.json → water.seed`; inside the cove
   (distance from cove centre < R) amplitudes scale by `cove_calm` (0.15); outside, ~0.5 m.
   `SampleSurface` returns height, the analytic normal, and the orbital velocity.
2. Material: the same sum in a Custom node (HLSL) reading `MPC_Water` (the C++ side writes the
   wave table to the MPC at BeginPlay and `Time` every frame via `UMaterialParameterCollectionInstance`).
   Vertex displacement on the sea plane (subdivide the plane near the island: a 1 m grid within
   600 m, coarse beyond — generated by script), normal from the analytic formula, not from
   finite differences.
3. **G-WATER-PARITY** (automation): a `SceneCapture2D`, orthographic, top-down over a 200 m
   square, rendering a debug material instance that writes `(Z + 1000) / 2000` to emissive; read
   the render target back (`UKismetRenderingLibrary::ReadRenderTargetRawPixel`), compare against
   the C++ provider at 100 points at the same `Time` → ≤ 2 cm. This is the gate that keeps the
   picture and the physics from ever disagreeing.
4. Depth read per `docs/look/water-shallow.md`, `water-pool.md` and `water-deep.md`:
   a three-stage ladder with a green middle; the
   L_Island absorption-in-the-seabed approach stays (cheap); foam collar from the real waterline
   (`gen_foam_band.py` exists). Gates: rule 5 green water per shot, shelf gates.
   Current sparse 20 km sea plane requires per-pixel fog. The 6 September Pass2 control
   enabled only `M_Water_Island.bComputeFogPerPixel`, preserving the graph, parameters,
   scene and neutral MPC. Reapply with
   `G/scripts/game/repair_water_fog_mcp.ps1 -RunId <unique-id>` after an intentional material
   regeneration; configuration is `G/scripts/game/water_fog.json`. Preserve fog itself.
   Inspect actual Game View (focus viewport, G): `CaptureViewport bShowUI=false` alone still
   shows editor-only collision proxies. Fog fix evidence is
   `G/docs/audits/2026-09-06-water-fog`; it does not pass the water look or VR budget.
5. Hydrodynamics now sample the moving surface (they already call the provider) — re-run
   G-FLIGHT-0 after this lands; a plane that bounced on flat water will porpoise on waves if
   the damping is wrong, and that is P1.H's problem, not E's — record, do not fix here.

### P1.F — vegetation to L1
1. Pine silhouettes: crowns 0.6·h wide from 0.30·h (`ART_MATCH_GOAL.md` Session 4 numbers),
   trunks visible; 3 LODs + a billboard per species via `set_lods`; `HISM.set_cull_distances(start, end)`
   per species (pines 0–1500 m, scrub 0–400 m to start); shadows: `cast_shadow` on but
   `cached_max_draw_distance`/`shadow` distance 60 m — measure the perf delta and record.
2. Rim canopy edge ramp ≥ 10 m (the scatter planner's `edge_inset_m` / clump controls in
   `plan_scatter.py`); bare rock between groups. Gates: canopy region gates; floaters = 0
   (`surface_test.py` exists — exact point-in-triangle against the rendered mesh).

### P1.G — aircraft to L1
1. `build_s21.py` grows real shapes: a lofted hull (bezier sections along X, mirrored), the
   parasol wing with a proper aerofoil section (NACA 4-digit extrusion), six struts, the V12
   nacelle with exhaust stacks, wingtip floats, fin/stabiliser with the hinged surfaces cut out
   of them (booleans, deterministic), an open cockpit cut into the hull with seat, panel,
   windscreen. Still ≤ 4 materials (paint, metal, wood, glass) on one atlas — `bake_uv.py` packs
   the atlas; the paint per the bible (`#fff7f1`→`#0f0202`, gloss 0.3).
2. Runtime: `PropHub` rotates at RPM; control surfaces rotate ±20° from the router's inputs
   (`SetRelativeRotation` on the hinge components). Gates: reads red and lit at the cove framing
   (the plane's crop `compare_to_ideal`), ≤ 6 draw calls (`stat scenerendering` in the probe).

### P1.H — flight to L1: the real model and the water

First isolate L_FlightTest collision from the sampled water and align pilot/assertion time to
completed simulation time. `SeaplaneVR.Flight.Smoke` now explicitly loads the collider-free
test GameMode, checks actual Chaos simulation shapes, and drives its unchanged four keys
and deadlines from completed physics observations. Run `pwsh -NoProfile -File
scripts/game/run_flight_test.ps1 -Filter SeaplaneVR.Flight.Smoke` after a current editor
build with source provenance; inspect the trajectory as well as the native result.
Its wet-contact smoke exit does not establish a controlled landing or a lagoon journey.
The initial callback's UObject access was replaced by the spec §9.4 POD bridge,
safe publication and fenced teardown; retain those contracts before tuning further.
The 2026-09-05 installed-source audit also rejects the old assumption that `AddCustomPhysics`
runs per substep in UE 5.8.2. First measure the integration callback's count/delta at 60/90/120 Hz
and under a hitch; evaluate the `PreIntegrate` candidate and its retirement protocol. Keep the
regression before selecting that API. See G/docs/audits/2026-09-05-chaos-execution-path.md.
Preserve synchronous maximum 1/180 s, MaxSubsteps=4; record actual deltas and render-rate
invariance. This is not fixed 120/180 Hz simulation. Each repair gets the existing per-sub-item cap.
Recover the original G-FLIGHT-0 consequence before claiming the L1 envelope.
1. `USeaplaneFlightModelComponent` grows per-surface aero: surfaces `{WingL, WingR, HStab, Fin,
   Fuselage}` each with area, position, orientation, `CL(α)` table (with stall: linear to 14°,
   drop to 0.9·CLmax by 20°), `CD(α)`, control effectiveness; forces summed at each surface's
   position (one total force/torque per substep still). `USeaplaneEngineComponent`: RPM state
   (first-order lag to throttle), torque curve, propeller thrust `T = CT(J)·ρ·n²·D⁴` with a
   simple `CT(J)` table (J = V/(n·D)); prop torque reaction on the hull. All tables in
   `s21_flight.json` → `DA_S21`.
2. Hydrodynamics L1: a keel line of 8 panels + the step + 2 float panels; per wet panel:
   hydrostatic lift as before + **planing lift** `0.5·ρw·V²·Awet·CLp(τ)` (τ = trim angle,
   `CLp` from a Savitsky-style table; zero aft of the step once planing), skin friction drag,
   yaw damping proportional to lateral velocity; a "hump" appears naturally around 8–12 m/s.
   The USNA seaplane appendix (research audit D) is the physics reference; keep it to tables,
   not a full Savitsky solver.
3. `USeaplaneScriptedPilot` becomes a real autopilot for tests: PID on pitch (target climb
   rate / altitude), roll (heading), throttle (speed), rudder (heading on water).
4. **G-FLIGHT-1** (automation, `L_FlightTest` then `L_Island`): (a) envelope sweeps — trim at
   fixed throttles and read stall speed (28–34 m/s), Vmax at sea level (80–95 m/s), climb rate
   at 50 m/s (≥ 4 m/s), roll rate at 50 m/s full aileron (45–90°/s); (b) the circuit — from the
   mooring: taxi to the lane, takeoff run ≤ 450 m, climb to 300 m, one circuit, descend, land on
   open sea with touchdown vertical speed ≤ 1.5 m/s and no bounce > 1 m, taxi back, moor.
   Write `gates/flight_envelope.json` and the trajectory CSV; the state file gets the numbers.
5. **Cap 3 per sub-item** (aero, engine, hydro, circuit). If after Pass 2 the envelope is still
   out, D-G5's JSBSim fallback — do not spend a third pass on aero.

### P1.I — VR player to L1: shore, boarding and physical controls

Use spec §7.4, §9.1/9.4, §10 and Phase 5/10 runtime contracts. Each sub-item gets <=3 cycles.

1. Implement the persistent possessed AVRExplorerCharacter and capsule → VROrigin →
   HMD/controllers hierarchy; keep the aircraft as a separate physics owner. Migrate the
   diagnostic aircraft camera without creating two active tracked rigs.
2. Implement beach/pier locomotion, turn, floor/collision validation and approach affordance.
   Minimum default comfort path: teleport plus snap turn; retain the spec's accessible modes.
   Use exported beach_spawn, jetty_end and reachable aircraft boarding/exit sockets.
3. Implement board → SeatedCalibrating → sit/confirm → Seated, stable seat basis after physics,
   bounded adjustment/recenter, clear input epochs, exit sweeps and recovery. Do not capture a
   standing boarding pose as the seated neutral pose. Do not attach the character root to Chaos.
4. Create the 20 expanded semantic actions/types from spec §10; use its existing context names and
   observed OpenXR interaction profile. Do not invent IA_GrabL/R, IA_Rudder or IMC_Sense in
   place of the canonical actions/contexts. Input mappings require the actual hardware probe.
5. Physical stick/throttle grabs use the spec's reach/hysteresis/ownership rules. Release
   returns the stick as configured but retains throttle per contract. Rudder, engine,
   moor toggle, menu/recenter and reset work through the same semantic router. Test source
   arbitration, release/focus clearing, handedness and gamepad fallback.
   Pitch trim follows spec §10.5: solver-owned retained elevator bias, actual-delta rate,
   both-button cancellation, full-stick authority and a physical-release barrier after
   context/focus loss. Build the editor, run FlightComponent and CommandBridge.Validity
   plus the Journey editor tests, then refresh the authored fixture audit through serial
   Unreal MCP. Run `scripts/game/run_journey_client.ps1 -Campaign journey-trim-p2-20260906
   -Cycle 1 -FixtureAudit <fresh builder.json>` for the expanded ClientBoarding scenario.
   This is the new trim sub-item's three-cycle campaign; completed boarding repair3/3
   stays historical and must not be relabelled as a fourth repair attempt. Keep the
   previous packaged boarding/canopy build available until trim is verified and packaged.
6. The physical gangway uses a separate populated fixture and campaign. Current source
   `G/scripts/game/journey_gangway_fixture.py` creates only `L_JourneyGangwayFixture`
   through Unreal MCP and verifies all world semantics outside the copied PlayerStart.
   CREATE1/RECOVER2 saved the fixture; fresh AUDIT verifies exact saved map/scene and
   native DLL bindings. Do not rerun those fixed historical mutation IDs. Run the client
   with `G/scripts/game/run_journey_client.ps1 -Scenario Gangway -Campaign
   journey-gangway-p2-20260906 -Cycle <next permitted cycle> -FixtureAudit <fresh result.json>`;
   EngineRoot is the installed **Engine directory**, or omit it for env.json.
   Cycle1 omitted the initial mouse release; test-only correction plus build/six focused
   Journey tests passed. Cycle2 found the step/aircraft intersection. Blender author2/export3,
   Unreal import2/apply1 and fresh AUDIT1 now verify a matching underside-only4cm derivative
   in production and fixture. `G/scripts/game/unreal_gangway_clearance.py` owns the new
   assignment and fresh audit; the original fixture helper retains its historical pins.
   Cycle3 clears the aircraft, moves0.475872degrees and faults on native pose comparison.
   Campaign is **PARKED3/3**; do not use another ID to create a fourth current-pass attempt.
   `G/scripts/game/analyze_gangway_pose_precision.py` proves that retained scene/native
   poses agree after quaternion normalization, while raw AngularDistance falsely exceeds
   the existing tolerance. Carry a finite/rigid quaternion normalization repair and a
   float-to-double regression into the next work pass; retain0.02cm/0.0001rad limits.
   Evidence: `G/docs/audits/2026-09-06-gangway-clearance/README.md`. No source/assets may
   change during a client. Next independent current-pass work is teleport/reset coverage.
   The test's partial raise/focus-stop result cannot pass full STOW/unmoor or G-JOURNEY.
7. Teleport is a separate production-shore campaign. `G/scripts/game/teleport_assets.py`
   through the fixed Unreal MCP `teleport_assets` tool inspects/saves six mappings and
   one preview material, preserving the complete production world. PREFLIGHT1/APPLY1
   are historical; only fresh AUDIT with a unique ID should run again. Build the editor
   and run `SeaplaneVR.Journey` (now eight editor tests), reopen production and discover
   tools serially, then AUDIT. Close that editor before running:
   `G/scripts/game/run_journey_client.ps1 -Scenario Teleport -Campaign
   journey-teleport-p2-20260906 -Cycle <next permitted cycle> -FixtureAudit <fresh result.json>`.
   EngineRoot is the installed Engine directory. Never alter source/assets during a client.
   Cycle1 transferred4.23m and passed collision/fade/tracking/release/menu checks, but
   actual minimization exposed a flat focus guard defect. Cycle2 passes after real
   viewport focus polling; near-head visual clipping is fixed. Cycle3 also passes and
   native screenshot review confirms both the arc and landing marker after moving the
   desktop prompt above the aim view. This campaign is scoped PASS3/3; no further attempt.
   Preserve native screenshots and all failures. No fourth current-pass campaign attempt.
   Desktop holds T/Enter, gamepad shoulders, and existing Touch candidate right stick
   forward/click use canonical actions; only observed PSVR2 input can establish Sense support.
8. Verify simulated hand/pose/state transitions, tracking/focus interruptions and repeated
   board/exit. Build and run the focused automation suite after C++ edits, then emulated
   stereo. Hand the current package to the user for a Sense-only G-JOURNEY run; emulation
   cannot pass physical interaction or comfort.

Fallback: retain the seated diagnostic entry while fixing a parked traversal/boarding defect,
but keep G-JOURNEY blocked. Shore movement and boarding cannot be removed from the product.

---

### P1.J — loop to L1

1. Implement UMooringComponent using the engineering spec Phase 9.7: bow within 0.5 m,
   heading <=15 degrees, water-relative speed <0.5 m/s, engine off/idle and clear sweeps.
   Use IA_MoorToggle, one reusable constraint, acknowledged input edges and safe scene-write
   boundaries. Permit the documented engine start at the mooring; prevent departure while
   constrained. Do not use the former 5 m / 1 m/s shortcut or invented IA_Moor action.
2. Recovery follows the spec's common teardown, input reset and comfort fade; cover capsize,
   beaching, out of bounds, blocked exits and tracking interruption. Recover to a valid
   mooring/shore state without losing the persistent tracked rig.
   The 6 September native physics dependency passes `SeaplaneVR.Physics.FlightComponent`:
   twelve real scene resets, native queued forces/torque, live-constraint refusal, new input
   generation/neutral acknowledgement and zero pending retirement tickets. Preserve
   `G/docs/audits/2026-09-06-recovery-core`; that primitive alone is not player acceptance.
   Integration is now scoped PASS2/3 in `journey-recovery-p2-20260906`. The existing UI Reset
   hold routes through URecoveryWorldSubsystem, with an Unreal-MCP-authored shore marker,
   current native body-response berth queries, common seat teardown and fade/focus barriers.
   Client1 completes three returns but exposes ten missing Custom-profile warnings; retain
   that result as superseded. Client2 uses the actual collision response table and also
   refuses a real berth obstruction; native/host PASS34.416s, zero warnings. Both renders
   remain AAA FAIL. Do not spend the unused third cycle on an unchanged passing theory.
   Reproduce only with a new justified change and a fresh source/map audit:
   `scripts/game/run_journey_client.ps1 -Scenario Recovery -EngineRoot <UE>/Engine -Campaign
   journey-recovery-p2-20260906 -Cycle <next permitted> -FixtureAudit <fresh result.json>`.
   Source: `scripts/game/recovery_scene.py` through serial Unreal MCP `recovery_scene`;
   modes PREFLIGHT/APPLY/AUDIT. Keep the dedicated fixture separate from production route
   acceptance. Automatic hazards, focus restoration on a real device, safe-air recovery
   and the compliant mooring contract remain open; the current recovery reuses the fixed
   berth fixture. Fresh package verification follows, with no retry of parked startup3/3.
3. Add engine/wind/surf audio and prop/water VFX as the ladder requires; use physics-derived
   parameters and bounded effects. This does not replace flight or transition tests.
4. G-LOOP proves the aircraft moor → unmoor → taxi → takeoff → circuit → land → taxi → moor
   twice, plus each recovery. G-JOURNEY (new implementation required) starts at beach_spawn
   and includes approach, board/calibrate, real control routing, lagoon departure, return
   and exit. Run that automated integration three times; archive state/trajectory evidence.
5. Package the current source/assets only after the relevant B/G/H/I changes are integrated.
   Run exact required packaged test identities using BuildScripts/RunPackagedTests.ps1
   with -PackagedBuild and -TestFilter, and archive a fresh package/source/content manifest.
   Existing scripts/game/launch.ps1 remains the public launcher. Verify the default shore
   entry and optional seated diagnostic separately. Obtain the user PSVR2 journey checklist.

Cap: three cycles per independent sub-item. A parked/missing headset result stays UNVERIFIED
and permits independent development, but does not pass the playable milestone.

---

### P1.K — performance to L1
1. P0.K1 has no accepted flight trace or named offender. First require the valid P1.H/J route and current package, then capture a baseline and name costs from Insights evidence. Typical order on this content: (1) sector LODs (P1.B),
   (2) foliage cull/LOD/shadow distance (P1.F), (3) water: single-sided, decimated sheet,
   capped glint exponent, no R32F LUT, (4) one directional light with 3 cascades at 2048,
   (5) material caps (rock ≤ 150 / 5, water ≤ 200 / 4, foliage ≤ 80 / 2).
2. After each: `perf_probe.ps1 -Packaged`; record; keep what helped; revert what did not.
3. Gate: proxy budget green (85% of §5.K) on the packaged `-AutoFly` loop.

### Pass 1 exit
Run the complete suite and explicitly report G-JOURNEY/G-VISUAL readiness. Tag the work
snapshot, commit reviewed content, deliver current captures/build/perf/checklist and carry
parked causes into Pass 2. Only call the result playable after the current packaged PSVR2
journey passes; pass advancement with parked work is not a substitute.

---

## 4. Pass 2 — everything reads (L2)

Refill from GAME-PLAN §5's L2 rows and `docs/look/LOOK-BIBLE.md`'s build plan, in track order.
Recipes where needed:

- **B-L2 — the weathered island.** Bring the T3 source's cavity and detail into the bundle
  itself: `40_runtime_export.sh` gains a `--render-source island_t3_final.npz` path that
  decimates per sector at LOD0 ≈ 900 k triangles total with cavity packed to vertex alpha
  (`gen_island_hi.py` is the reference implementation); collision still derived from the same
  export. Steepening (`steepen_island.py`) becomes a parameter of the Blender source, not a
  post-process. Gate: G-WORLD agreement unchanged; rock gates on all three framings.
- **C-L2 — sky and reflections.** The bible's sky (`docs/look/sky.md`): blue constant to the
  horizon, cumulus with mass, haze that does not wash the island; the sun disc tracks the light
  (`MPC_Sun.SunDirWS` — `sun_mpc.py` already writes it); reflection captures (`SphereReflectionCapture`
  ×3 inside the cove) so the pool mirrors rock, not sky. Gates: sky/cloud, channel gate.
- **D-L2 / F-L2** — the bible's element files, section by section, each ≤ 3 cycles, each
  measured on its region crop; ledge colonies on real bed treads via the scatter planner's
  slope/ledge detection; bare rock between groups.
- **E-L2 — sparkle, wet band, wake.** Analytic sun lobe from the one sun (exponent ≤ 400 —
  the pow-900 lobe aliases in stereo), wet-sand band ±0.4 m of the waterline, hull wake and
  spray tied to the hydrodynamics' wet-panel speeds. Gates: glitter corridor, clip ≤ reference.
- **G-L2 — the cockpit at VR fidelity.** Complete the missing live instruments in the current
  G sweep. `G/scripts/game/instruments/panel.json` defines the first derivative: five separate
  mesh needles for current still-air speed, world-zero altitude, vertical speed, world heading
  and body-velocity sideslip; RPM is visibly INOP until a solver-owned engine state exists.
  Use one `USeaplaneInstrumentComponent` per aircraft, reading completed physics after the
  Journey tick. This replaces the proposed global `MPC_Cockpit`, which would share readings
  between aircraft. No input/physics writes and no decorative propeller-RPM proxy as a gauge.
  Author/save/reopen/export with Blender MCP; `import_instrument_assets`, then
  `preflight_instrument_scene` / `apply_instrument_scene` through Unreal MCP. These fixed tools
  use fresh run IDs, preserve the old cockpit assets, and save only the new assets/named map.
  Restart before `audit_instrument_assets` / `audit_instrument_scene`; compare saved hashes and
  use native gameplay observations to verify needle motion and invalid-data visibility.
  Thin needles share their Panel's bounds only after the native full-sweep containment
  check passes. Keep global `r.AllowOcclusionQueries` enabled for acceptance captures;
  compare close, seated-eye and angled views. Runtime visual nulls must use native setters
  through `probe_instrument_render`, restore explicitly, and end PIE without saved changes.
  The instrument-culling audit retains the failing/default, no-query and restored controls.
  The current lettering derivative uses `lettering.json`, Blender MCP `author_lettering.py`
  and `export_panel.main(cycle='2', export_pass='3')`. Its Unreal MCP `instrument_lettering`
  modes are PREFLIGHT →IMPORT →APPLY →fresh AUDIT; all use new run IDs, the APPLY ID is
  pinned to `p2-lettering-apply-1`, and ROLLBACK explicitly restores the previous Panel.
  Existing import/scene tools remain pinned to their earlier derivatives; do not reuse them
  against the new Panel by weakening their guards. The later audit documents map494413d3,
  clearer matched-eye lettering and still-unresolved tangent/stereo requirements.
  After C++ changes, build the editor and run `SeaplaneVR.Journey` with current provenance.
  Keep all failed results and the three-cycle cap for each independent step; a saved derivative
  or unit-test result is not seated/stereo readability or full cockpit acceptance. Finish
  real RPM, rigging wires, instrument appearance and the stick/throttle the hands actually hold.
- **H-L2 — feel.** Trim, adverse yaw, prop torque and P-factor, ground effect over water
  (lift ×(1 + k·(b/h))), gusts (seeded, small); porpoising avoided by tuning step position and
  pitch damping — a test that runs the takeoff 20× with seeded gusts and asserts no pitch
  oscillation > ±5° for > 3 s; hands-off trimmed 30 s segment holds ±15 m.
- **I-L2 — comfort.** Fixed-horizon option, vignette on angular rate > 60°/s, cockpit frame
  always visible, snap-to-seat, spectator view on the monitor. Headset items.
- **J-L2** — onboarding text on a cockpit card, rumble (the only haptic PSVR2 exposes on PC),
  spatial surf/wind, settings menu (MSAA 2×/4×, `vr.PixelDensity`, comfort options),
  scalability tiers in `DefaultScalability.ini`.
- **K-L2 — on the device.** Requires the headset checkpoint: `stat unit` readings from the user
  (§9) → the emulation ratio → `perf/calibration.json`; then the real budget applies.

Pass 2 review: every style-rubric row at least ACCEPTABLE with each TARGET gap named;
retain raw historical shot_stats/similarity diagnostics without using composition as a scale
constraint. Device perf and envelope ±10% remain required for acceptance. Tag the work snapshot
and deliver the seven views plus a moving stereo route, clearly labelling parked gates.

Recorded 2026-09-06 work checkpoint: `G/docs/audits/2026-09-06-pass2-exit/README.md`.
Full `run_gates.ps1 -NoUba` cycle2 is47 PASS/13 FAIL/69 SKIP; exact30 automated
identities pass, five current campaigns remain open. Cycle1's missing recovery-source
binding is retained; the launcher now binds all15 source files and its host control
rejects an omission. `archive_pass2_audit.py --cycle 1` and `--cycle 2` preserved each report and
native producers before another run. Do not overwrite those archives.
`capture_pass2_views.ps1` captured seven serial native MCP editor Game Views only
after discovery, clean-map inspection and verified Game View; all1050 content hashes
were preserved. Six visual rows FAIL, VR integration UNVERIFIED. Moving stereo route,
device perf and envelope acceptance are absent. This is an unfinished work-pass tag,
not L2 acceptance. Pass3's GAME-STATE queue starts with the inherited gaps in track order;
gangway/startup were not retried past their Pass2 caps.

---

## 5. Pass 3 — finished (L3)

Current inherited A checkpoint: the explicit receipt reader and rendered isolated Chaos
campaign1 pass; see `G/docs/audits/2026-09-06-current-campaigns/README.md`. Run the27 receipt,
13 catalogue/selection and7 retained-build controls with
`scripts/game/current_client_campaigns_selftest.ps1`, `client_campaign_gate_selftest.ps1`
and `python scripts/game/campaign_build_provenance_selftest.py`. Host-only aggregation is
`scripts/game/run_gates.ps1 -SkipBuild -SkipCapture -SkipPerf`; it revalidates existing
receipts and starts no engine. The A checkpoint's30/30 automated plus2/5 campaigns is historical
after the B/D saved wood/map change. Post-wood host-only validation is13 PASS/44 FAIL/72 SKIP:
earlier native passes remain retained, but current Content bindings are incomplete. Do not
restamp them or rerun passing campaigns merely to re-green art bindings.
Selections are pinned in `client_campaign_evidence.json`; never auto-pick a newer run.
An explicit new isolated flight attempt uses
`scripts/game/run_chaos_client.ps1 -Campaign <new-pass-campaign> -Cycle <1..3>`.
Do not repeat the passing `chaos-rendered-p3-20260906` cycle1 or reuse its directory.
This does not authorize a retry of the parked Pass2 gangway/startup campaigns.
Current production capture/world adapters require B's native current-map proof; legacy
L_Island or static editor images cannot satisfy the runtime/stereo/package contracts.

Pass3.E water controls are now PARKED3/3. See
`G/docs/audits/2026-09-06-water-backing/README.md`: backing material match leaves the square;
a Blender/Unreal MCP subdivided backing reduces wash but leaves/reverses the aerial seam.
Both scene changes are restored. The grid remains an unused diagnostic asset. Do not invoke
another current-pass water tuning render or the unaccepted candidate SAVE mode. Continue F
from GAME-STATE; a later permitted water campaign must address seabed/backing continuity.

Pass3.F distance subitem is saved/fresh verified at2/3 controls. See
`G/docs/audits/2026-09-06-canopy-distance/README.md`. The21 canopy HISM groups now use
0/220000cm, preserving all18,367 instances and other scene fields. Map `a00e0d43…` is current.
`G/scripts/game/canopy_distance.json` is the current distance layer after the historical
placement profile; do not replay the old150000cm placement policy as current acceptance.
Do not repeat the passing cull control. Continue crown shape/colour/coverage with fresh
ground and route footprint checks for any scale/geometry change. Moving transitions,
stereo and device budget remain open; static framing coverage cannot pass them.

The subsequent Pass3.F palette subitem saves two leaf-tone instances and28 role slots;
fresh editor verification passes. Current map is `f6daa676…`,1058 Content packages.
See `G/docs/audits/2026-09-06-canopy-palette/README.md` and the tunable palette profile.
One visual palette control was used; asset CREATE2 corrects an installed native setter
that always returns false by requiring exact value readbacks (failure retained).
Do not replace geometry based only on the coarse close view: first isolate LOD selection
from source shape/normals. Preserve the saved distance and palette overlays in later work.

That diagnosis is now retained in `G/docs/audits/2026-09-06-canopy-shape/README.md`:
all106,906 source leaf polygons and320,718 effective corner normals are flat; the single
temporary full-detail control retains foreground faceting. The global CVar is restored
to-1 and all1058 saved Content files remain unchanged. BEGIN1 counted hidden historical
groups; BEGIN2 explicitly verifies all49 hidden groups and21 visible groups. Do not repeat
this resolved source diagnosis or ship forcedLOD0. Continue a bounded Blender derivative
for crown normals/leaf detail, preserving geometry correspondence through export/import
and all LODs, plus the saved palette/distance and ground/route contracts.

That normals-only subitem now passes its scoped saved/fresh control. See
`G/docs/audits/2026-09-06-canopy-normals/README.md`: AUTHOR2 saves2969 smoothed lobes while
preserving80 lobes that cannot meet the unchanged0.002 native normal tolerance; EXPORT1
and native import/fresh audit verify21 meshes/all84LODs through actual serialized and
render-buffer normals. One matched visual control with restoration shows smoother closed
lobes; coarse cards and silhouettes remain visible. Current map `ff410933…`,1079 packages,
same18,367 instances, palette and0/220000cm culls. Preserve the saved overlay in
`G/scripts/game/canopy_normals.json`. Do not repeat the passing normal conversion/null.
The next independent F subitem needs a visible improvement to leaf-card/branch/crown
detail; renewed ground/route clearance is required if any footprint changes. Keep moving
LOD/stereo/cost and full visual acceptance open. No current package or device pass is implied.

The subsequent F leaf/branch pilot is PARKED3/3 without a saved tree. See
`G/docs/audits/2026-09-06-canopy-detail/README.md`: original CC0 pine textures are retained,
but the colour round trip fails0.287145 against0.01 before geometry; do not widen the
threshold or invoke AUTHOR4. No Unreal asset/scene change. Future art work must explicitly
control source-linear/file-sRGB conversion before making the tree and retain original
source provenance. The current production map/1079 Content packages remain unchanged.
G held-control/moving-instrument acceptance and H populated departure remain open. Continue
the independent Pass3.I gangway pose normalization prerequisite now: preserve rigid-input
validation and0.02cm/1e-4rad thresholds; add float-to-double and real-rotation-error regressions,
build/test, fresh MCP fixture audit, then `run_journey_client.ps1 -Scenario Gangway -Campaign
journey-gangway-p3-20260906 -Cycle <1..3> -FixtureAudit <fresh result.json>`. This is the next
work pass, not a fourth attempt in the parked Pass2 campaign. Record full STOW/unmoor and
focus as unverified until actual native evidence demonstrates them.

That Pass3.I precision repair now passes its scope. See
`G/docs/audits/2026-09-06-gangway-pose/README.md`: unchanged tolerances, focused native
regressions, current build provenance, fresh whole-map/clear-start MCP audit and
ClientGangway cycle1 PASS. Actual partial raise reaches15.1505degrees; all six scene/four
native poses agree, real minimization stops198 frames, mooring remains engaged. No full
STOW/unmoor or focus restoration is demonstrated. Do not spend the remaining cycles on
this passing theory. Continue an independent full-STOW/unmoor departure test and then
populated flight/moving instruments, while preserving existing interlocks and source-bound
client evidence. Keep physical Sense, full shore/return/exit, package and90Hz gates open.

The independent Pass3.I full-STOW/unmoor campaign is now `SeaplaneVR.Journey.ClientUnmoor`.
Its dedicated command is `G/scripts/game/run_journey_client.ps1 -Scenario Unmoor -Campaign
journey-unmoor-p3-20260906 -Cycle <1..3> -FixtureAudit <fresh result.json>`. Retain each
attempt; never reuse its directory. Use the existing `audit_gangway_pose_fixture` MCP
operation after a current editor build and before each changed-source client attempt.
The required campaign catalogue/selected reader now enumerate six campaigns and36 total
identities; the automated editor/common27 plus legacy3 inventory stays unchanged.
Client1 reached a real near-pole scene-rotation fault. The installed Unreal conversion
path reproduces it in a transient hierarchy; a public rotation-cache fix passes focused
GangwayMath without widening thresholds. Verify all ten actual poses at full90degrees,
then mapped M release, no held-key recapture, completed neutral-reset epoch and continued
physics. Do not promote a fixed-fixture release into production compliant-mooring or
taxi/flight/shore/device acceptance. ClientGangway's earlier passing focus scope stays
separate. Save the new native receipt under the Unmoor identity explicitly.

ClientUnmoor cycle2 now passes the scoped contract: full90degree STOW, actual M fixture
release, acknowledged epoch2→3 and255 distinct neutral completed frames, native0/zero
test warnings. The earlier cycle1 near-pole fault is retained. Current source/build
receipt and fresh MCP9556 world audit bind client20044. See
`G/docs/audits/2026-09-06-gangway-unmoor/README.md`. Keep cycle3 unused for this passing
scope. Next advance populated departure and moving cockpit controls/instruments;
return/capture/lower/exit, compliant mooring and full shore route remain required.

Pass3.G now corrects the moving throttle acquisition target. The saved18cm rail
previously moved outside the12cm idle-anchor grab radius. Input acquisition and
presentation share `SeaplaneCockpitControlMath.h`; the original grip thresholds,
release barriers, clearance query and60cm idle-anchor travel boundary remain.
Build1 and focused PresentationMath1 pass, followed by9/9 editor Journey tests with
zero warnings. Fresh serial MCP20212 `audit_cockpit_grip_binding` verifies current
mesh/anchor/travel/default-class bindings and unchanged world/all1,079 packages.
See `G/docs/audits/2026-09-06-throttle-regrab/README.md`. This completes the scoped
source/math/binding correction at1/3, not tracked-hand interaction or moving-flight
acceptance. Do not repeat the passing null. Next continue populated departure and
moving controls/instruments. The six selected rendered receipts need current source
bindings after this header/code change; preserve their historical native outcomes.
The guarded `BuildScripts/Start-UnrealMcp.ps1 -EngineRoot <UE installation root>
-EvidenceDirectory <absolute workspace gates subdirectory>` opens the fixed production
map, checks for an existing authoring owner/port, stays on port8000 and records PID/start.
Use actual MCP list/describe/inspect after launch. For native tests pass EngineRoot explicitly;
for build provenance use the canonical `gates/test_build_inputs.pending.json` snapshot
before the build, then `test_coverage.py --write-build-provenance --prebuild-snapshot`.

Pass3.H departure geometry survey now consumes its three attempts. The first two
failures are probe API/attachment assumptions; third native result remains FAIL:
four straight900m hull/visual bounds sweeps are clear, a real dock negative control
blocks,81/111 rays find a bed7.2896–19.9196m deep,30 find no bed within20m. A missing
hit is not a measured depth. See G/docs/audits/2026-09-06-departure-clearance/README.md.
Do not repeat `audit_departure_lane` in this current-pass survey or promote the
partial observations to taxi/flight acceptance. All1079 Content unchanged; no C++
change or rebuild; native compiled provenance still validates. Next independent
powered taxi/control-routing test must start with actual mapped board/STOW/unmoor
and cover the berth-to-runway turn before takeoff. Preserve existing interlocks;
no teleport-to-runway or bypass of the owned explorer input path. Current package,
full return, moving instruments, physical Sense and visual/device acceptance remain.

Pass3.H powered-taxi now PARKED3/3. The retained command was
`scripts/game/run_journey_client.ps1 -Scenario Taxi -Campaign journey-taxi-p3-20260906
-Cycle <1..3> -FixtureAudit <fresh result.json>`. Do not run a fourth attempt or
rename this campaign to evade the cap. Cycle1 exposes missing rudder propwash;
cycle2 follows both turns but stops outside2m/5deg; cycle3's stricter cut guard
never agrees before the path endpoint. No limits were relaxed. ClientTaxi is the
seventh required rendered campaign,37 identities overall.

The runtime propwash change is built and tested: native FlightComponent and27
editor identities pass; after the final test-pilot edit,9 Journey tests pass.
Fresh MCP `audit_gangway_pose_fixture` now verifies actual propwash data and authored
prop/rudder geometry as well as both complete maps, clear start and all saved
Content. Source-derived coverage0.7 remains a design estimate. Current compiled
proof is retained in G/gates/p3-taxi/build-provenance-3.json; no asset change.

Because rudder physics changed, the existing isolated-flight campaign used its
remaining cycle2 via `scripts/game/run_chaos_client.ps1 -Campaign
chaos-rendered-p3-20260906 -Cycle 2`. PASS160.802 completed solver seconds including
circuit/engine-off landing. Preserve this result; do not repeat passing cycle3.
Selected reader now yields CURRENT_PASS Chaos and CURRENT_FAIL Taxi; five older
rendered receipts remain UNVERIFIED. Raw failures and source revisions are in
G/docs/audits/2026-09-06-powered-taxi. Full return/populated flight, moving gauges,
physical Sense, package and visual/device acceptance remain required. Continue the
independent G/I work queue, including the stale mooring-release status prompt.

- A-L3: clean-clone reproduction of the tagged gate report (`git clone` into a temp dir, run
  `rebuild_world.ps1` + `run_gates.ps1`, diff the deterministic fields).
- B/F-L3: HLOD or distance culling so a 90 s flythrough has zero LOD pops in a frame-diff
  (`perf_probe` also records per-frame screenshots at 2 fps; `pop_detect.py` flags > 3% pixel
  change between consecutive frames that is not explained by camera motion).
- C-L3: bake artefact sweep at every LOD switch; exposure comfortable (headset).
- D-L3: close-range detail for the seat view (micro-normal, roughness variation; no tiling
  tell at 2 m — headset item).
- E-L3: planing spray, prop wash; if translucency cannot hold 90 on the device, opaque water
  with a depth fake (recorded in DECISIONS).
- G-L3: hero materials, prop blur disc, `docs/vr/AIRCRAFT_PROVENANCE.md` rewritten to "ours,
  distributable".
- H-L3: 20-minute soak with measured synchronous substeps under the spec's 1/180 s maximum with no NaN and no energy growth; trend comparison
  against JSBSim on the same inputs within 15% if the plugin was ever installed.
- I-L3: polish and repeatedly verify the mandatory shore/boarding/calibration/exit journey; no seated-start replacement.
- J-L3: release handoff per spec Phase 17 — clean-machine package, README, all provenance.
- K-L3: 10% headroom; no hitch > 20 ms in a 10-minute soak; shader precompile at boot.

Pass 3 completion requires every mandatory runtime gate, G-JOURNEY, G-VISUAL, current
reproducible package and device budget, plus the user's headset journey and visual approval.
Do not tag a parked work snapshot as a completed release. A required blocked gate remains open.

---

## 6. Per-step discipline (apply to every step above)

1. **Before:** write the step's id and the intended single change into the state file's log.
2. **Change:** one thing. If a step needs two changes to mean anything, split it.
3. **Build/capture/test:** the smallest artefact that shows the consequence. Editor commandlet
   for building (`-NullRHI` fine); full editor or `-game` for anything that renders or times.
4. **Measure:** the named gate, read whole. Check the artefact's mtime against your edit.
5. **Look:** open the capture or the trajectory plot. The instrument is an aid.
6. **Record:** tick / park / revert with numbers; commit with the gate; move on.
7. **When stuck:** theory two → null test; a number that will not move → measure the gate on the
   references; cycle three → park.
8. **When another agent's work appears** (a dirty tree, a new commit, a changed level): log it,
   rebuild from the bundle rather than on top of hand edits, and never revert their commit.

---

## 7. What to ask the user, when

| when | what | where |
|---|---|---|
| now, once | veto or accept D-G2 / D-G6 / D-G10; one agent at a time; driver update | GAME-STATE BLOCKED U-1..U-4 |
| end of every pass | the ten-minute headset checklist (GAME-PLAN §9) | GAME-STATE "Headset checklist — Pass N" |
| any criterion change | the DECISIONS entry with reference measurements, before it takes effect | DECISIONS.md + BLOCKED |
| I-L3 | usability/comfort review of required boarding and exit | headset evidence |
| G-L3 | keep the scripted S.21 or commission a hero model | BLOCKED |

The agent never waits on any of these; it records, recommends, and takes the next item.
