# PSVR2 plan digest — what the existing plan commits to, and what exists

*Agent digest of `../seaplane-vr-game/docs/PSVR2_UNREAL_IMPLEMENTATION_PLAN.md` (3,080 lines),
`docs/vr/*`, the C++ under `unreal/SeaplaneVR/Source/`, and the island pipelines, 2026-09-04.
Cited by `docs/goals/GAME-PLAN.md`.*

## Executive summary

1. The plan is a 17-phase execution contract whose own line 3 reads: `Status: implementation plan; no runnable Unreal game exists yet` — still accurate.
2. Two of eighteen gates are evidenced: **G0** (island artifact frozen) and **G1** (C++ project + packaged Win64 test shell). **G2** is blocked on a physically absent PSVR2 HMD; **G3–G17 are not started**.
3. Production C++ totals **53 lines** (a module stub + a 6-line `AGameModeBase`). Everything else is diagnostics (480 lines) and tests (665 lines). There is **no** flight model, buoyancy, pawn, VR pawn, input mapping, or cockpit code anywhere.
4. Renderer config matches the plan's Forward/MSAA4×/Instanced-Stereo/no-Nanite/no-Lumen baseline exactly — but was *asserted*, not *measured*: `docs/vr/PERFORMANCE_BASELINES.md` says no VR performance gate has been measured.
5. The island art in `L_Island` comes from the **third**, unplanned `tools/unreal_art/` route; the Blender G0 sectors are imported but render nothing. Neither island level is the default map — the .uproject opens `L_Boot` (empty) / `L_VRTemplateBaseline` (stock Epic template).
6. `Seaplane_Source.glb` is a **Tripo AI generation**: 22 unnamed `part_N` meshes, 1.5 M triangles, flat hierarchy, no cockpit interior, no named control surfaces, unknown license.

---

## 1. The plan: structure, commitments, evidence

**Structure.** Sections 1–17 plus Phases 0–17 at §12 (`:812–2723`). Each phase carries Outcome → work → automated checks → manual/headset checks → an exit gate `G<n>_<NAME>`. Then §13 file map, §14 test catalog, §15 work packages, §16 risk register, §17 references.

**Commitments (quoted).**

| Area | Plan | Where |
|---|---|---|
| Renderer | "Forward Shading; MSAA, starting at 4×…; Instanced Stereo; DX12 unless…; static/baked indirect lighting; no Lumen…Virtual Shadow Maps…; no Nanite in the Forward production profile" | `:342–350` |
| Plugins | OpenXR, XRBase/HMD, Enhanced Input, Functional Testing, Python, Niagara, MetaSounds; "Disable legacy SteamVR, Oculus, Windows Mixed Reality, OpenXREyeTracker" | `:336–338` |
| Pawn | "One persistent possessed `AVRExplorerCharacter`"; boarding "never attaches the `ACharacter`, capsule, `VROrigin`, camera, or controllers" | `:366–368` |
| Flight model | "custom Chaos rigid-body flight model rather than a wheeled-vehicle approximation"; "synchronous Chaos substepping (`bTickPhysicsAsync = false`) and `FBodyInstance::AddCustomPhysics`"; "exactly one total force and one total torque per substep" | `:44`, `:357`, `:361` |
| Water | "Shared `IWaterSurfaceProvider` for material/wave parameters and hydrodynamics" | `:359` |
| Input | 6 Enhanced Input contexts + 19 semantic `IA_*` actions | `:729–765` |
| Perf | "median Game Thread < 7.0 ms; median Render Thread < 7.0 ms; median GPU < 9.5 ms; p95 … < 10.0 ms; p99 … < 11.11 ms"; "<0.1% compositor-reported dropped/missed application frames" | `:314–322` |
| Testing | Editor + packaged Automation + Gauntlet; "An automated desktop test cannot pass a headset gate." | `:35`, `:2861` |

**Phase-by-phase verdict** (claim source `docs/vr/STATUS.md:57–63`).

| Phase / gate | Planned | Evidence in repo | Verdict |
|---|---|---|---|
| 0 · G0_SOURCE_TRUTH | Freeze one island artifact, hashes, collision, foliage CSVs | `artifacts/island/island-6a94452fb58f8072/{manifest.json,SHA256SUMS,QUALITY_REPORT.md,…}` | **done** |
| 1 · G1_PROJECT_BASELINE | C++ project, build/test scripts, packaged shell | `Saved/Gates/G1_PROJECT_BASELINE/g1_automated_evidence.json` → `"AUTOMATED_PORTION_PASSED"`, 17 `BuildScripts/*.ps1` | **done** |
| 2 · G2_PSVR2_OPENXR | Headset stereo/pose/input/haptics proof | `g2_host_probe.json` → `"hmdPresent": false`, `"senseControllerCount": 2`, `"steamVrIsActiveRuntime": true` | **partial (hardware-blocked)** |
| 3 · G3_RENDERER_LOCK | Choose renderer *by measurement*, A/B | Candidate A hard-coded in `DefaultEngine.ini:6–24`; no B, no timings | **not started** |
| 4 · G4_ISLAND_IMPORT | Idempotent importer, scale/orientation probes, collision validation | 152 assets under `Content/Generated/Island/`; **no** probe or collision-validation evidence | **partial** |
| 5 · G5_VR_EXPLORER | `AVRExplorerCharacter`, locomotion, wading | Zero C++ hits. Only stock `BP_XRPawn` | **not started** |
| 6 · G6_AIRCRAFT_ASSET | Blender derivative, pivots, sockets, cockpit, physics body | `Content/SeaplaneVR/Aircraft/` = `.gitkeep`; license unresolved | **not started** |
| 7 · G7_SHARED_WATER | `IWaterSurfaceProvider` | `.gitkeep`; Water plugin enabled but unused | **not started** |
| 8 · G8_AIR_MODEL | Force-and-moment solver | `Public/Flight/.gitkeep` | **not started** |
| 9 · G9_SEAPLANE_DYNAMICS | Buoyancy probes, planing | none | **not started** |
| 10 · G10_VR_COCKPIT | Boarding, seated calibration | `.gitkeep` | **not started** |
| 11 · G11_VERTICAL_SLICE | Beach→flight→beach loop | `L_IntegratedTest.umap` is 8,508 bytes — empty | **not started** |
| 12 · G12_RUNTIME_ART | Rock/sand masters, foliage runtime, art budgets | Substantially attempted — via the **out-of-plan** `tools/unreal_art/` harness, ungated, unprofiled | **partial / off-plan** |
| 13–17 | Audio/VFX/haptics, game loop, comfort, performance tiers, release | none | **not started** |

Nothing in the plan is checkboxed except §6.1's ten unticked functional acceptance items (`:245–254`).

---

## 2. The C++ (1,266 lines total)

**`SeaplaneVR` (runtime) — 53 lines of actual code.** `SeaplaneVRGameModeBase.cpp:3-6` is the entire gameplay layer: a constructor setting `bStartPlayersAsSpectators = false`. Six planned subsystem folders are `.gitkeep`: `Flight/`, `Interaction/`, `Objectives/`, `Recovery/`, `Water/`, `XR/`. `SeaplaneVR.Build.cs:16-17` already links `EnhancedInput` and `HeadMountedDisplay`.

**`SeaplaneVROpenXRDiagnostics` — 480 lines.** An `IOpenXRExtensionPlugin` capturing `RuntimeName`, `SystemName`, `SupportedExtensions`, interaction profiles, per-eye recommended width/height/samples, `StereoViewCount`. Infrastructure only, no consumer.

**`SeaplaneVRTests` — 665 lines, 4 automation tests**: `Smoke.ModuleLoad`, `Smoke.XRPluginPolicy` (legacy XR plugins must be off), `Smoke.RendererBaseline` (asserts `vr.InstancedStereo==1`, `r.MSAACount==4`, motion blur/DOF/RT/VSM off), `Content.RequiredMaps` (8 maps load, `WorldToMeters == 100`). Plus `SeaplaneChaosRegressionTest` — opens `L_FlightTest`, spawns a probe, asserts ≥3 custom-physics callbacks before and after body recreation. The probe (331 lines) sets a target inertia tensor and verifies readback, exercises constraint activation/break, registers `AddCustomPhysics`, proves a write fence. Header: *"It owns no production behavior or tuning."* It validates the mechanism the aircraft will use; the aircraft does not exist.

**Running tests.** `BuildScripts/RunTests.ps1` → `UnrealEditor-Cmd.exe <proj> -unattended -nop4 -NullRHI -ExecCmds="Automation RunTests SeaplaneVR;Quit" -ReportExportPath=… -TestExit="Automation Test Queue Empty"`. `RunPackagedTests.ps1` and `ProveG1.ps1` chain the packaged path.

---

## 3. Config

`DefaultEngine.ini:1-4`: `GameDefaultMap=/Game/SeaplaneVR/Maps/L_Boot`, `EditorStartupMap=…/L_VRTemplateBaseline`, `GlobalDefaultGameMode=/Script/SeaplaneVR.SeaplaneVRGameModeBase`. Renderer `:6-24` as the plan; `[SystemSettings]:58-68` repeats and adds `r.Nanite=0`. **DX11** (`:29-36`): "The installed RTX 3070 driver (560.94) rejects several UE 5.8 DX12 PSOs" — a documented, evidenced exception (six PSO failures). Physics `:41-46`: substepping 180 Hz, 4 max, synchronous — matches §7.3. `+MapsToCook` lists 8 maps. `DefaultGame.ini`: `bStartInVR=True`. `DefaultInput.ini`: Enhanced Input classes only, **zero mappings**. Only Epic's template actions exist (`IA_Move`, `IA_Grab_*`, `IA_Shoot_*`…).

---

## 4. The island pipelines

**`tools/unreal_art/`** (≈170 files): `env.sh` (MSYS path guards) → `gen_rock/sky/water_n.py` (numpy textures) → `build_rock/water2/foliage.py` (materials) → `grade.py` → `render.sh LS_Compare` (**`-game` renderer**, so captures reflect VR settings) → `cmp_stats.py`. Heavy hitters: `plan_scatter.py`/`apply_scatter.py` (HISM foliage), `steepen_island.py` (`z' = Zref*(z/Zref)**p`, 839 k verts moved, max lift 18.5 m), `gen_island_hi.py` (re-exports `island_t3_final.npz`, 4.05 M tris, cavity → vertex alpha), `lock_exposure.py`.

**`QUALITY_REPORT.md`** grades the *Blender export*, not the runtime: 46 objects, 3,906,856 tris, 20,271 foliage instances; PASS on n-gons, loose verts, winding, UVs, **UV1 lightmap channel**, applied transforms. No VR-relevant grades — no triangle budget, draw calls, shader cost, stereo cost.

**Levels.** `L_Boot` (empty), `L_VRTemplateBaseline` (stock), `L_VRDiagnostics`/`L_FlightTest`/`L_WaterTest`/`L_IntegratedTest`/`L_IslandTraversal` (~8.5 KB empty shells), `L_Island` (1.66 MB, the only populated one, **dirty in the worktree**). Plus untracked `L_UnityIsland` from the Unity bridge.

**Which pipeline is in `L_Island`?** Both; only one renders. `docs/ART_MATCH_GOAL.md`: "The visible island is **`A_Island_T3_Reference_UV`**. The `Island_Sectors_SM_Island_*` actors report `visible=True` but render nothing — they are legacy/collision." So the **T3 mesh renders; the G0-frozen sectors are inert**, which voids the G4 import contract. `steepen_island.py` moved the RENDER mesh by up to 18.5 m; whether collision moved with it is unrecorded.

**On the claim "the references were painted over frames of this island."** For: exact Unreal camera poses per reference. Against: the five PNGs were added in the same commit that makes the claim, with no provenance; their mtimes predate `steepen_island.py`; and the same document's gap list says the silhouettes **do not match** ("REF_A is a mesa … ours ramps into the water"). Unverifiable and contradicted. Treat the references as references.

---

## 5. The seaplane asset

`docs/vr/AIRCRAFT_PROVENANCE.md`: **development use only; redistribution blocked**; creator/source/license unknown. Reading the GLB: `"generator": "Tripo"` — an AI text/image-to-3D generation. 22 nodes / meshes / materials, 66 images; every node a childless `part_N_primitive0`; exactly **1,500,000 triangles** (a generator cap). Inferred: `part_1`/`part_3` wings, `part_16` fuselage, `part_14/17/18` empennage, `part_11/12` floats, `part_0` nose, `part_21` a zero-thickness disc (propeller blur plane).

**No cockpit interior, no control surfaces as parts, no propeller hub.** Every pivot, socket, hinge, LOD and collision primitive must be authored from scratch — as the plan's own §3.5 says: "The aircraft is a visual source, not a gameplay vehicle."

---

## 6. Frank assessment

Runnable today: a UE 5.8.2 C++ project that compiles, packages, passes 8 smoke tests, launches on D3D11, and opens an empty boot map; separately an art level that renders an island. **There is no game.** The ratio is ~3,080 plan lines + ~15 status documents to 53 lines of gameplay C++. The engineering that exists is rigorous (the Chaos probe, honest gate JSONs); the failure is scope allocation — five weeks went into island appearance, Phase 12, nine gates early.

**Five largest gaps:** (1) the entire simulation and player layer is absent; (2) input is entirely unbuilt; (3) the renderer lock and every performance number are unmeasured — "the 90 Hz target is an aspiration with no denominator"; (4) the island pipelines have diverged and G0/G4 no longer bind the runtime — nobody has picked one; (5) the aircraft is a licensing and topology dead end.
