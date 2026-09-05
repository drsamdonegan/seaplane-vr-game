# VR implementation status

## Current pointer — 2026-09-05

Live queue: [GAME-STATE](../../../Seaplanes/docs/goals/GAME-STATE.md).
Current order: [GAME-RUNBOOK](../../../Seaplanes/docs/goals/GAME-RUNBOOK.md).
Evidence review: [execution audit](../audits/2026-09-05-execution-audit.md).
Pass 1 has begun; world/aircraft/flight/package/performance still carry parked Pass 0 causes.
The complete PSVR2 shore-to-flight experience and target visual quality are not verified.
The 07:05 whole-suite snapshot is 60 PASS / 32 FAIL / 1 SKIP / 1 INFO, with known
freshness/context-coverage limitations. Later individual tests do not replace that snapshot.
Use the runtime spec for system contracts, not the old phase order or gate progression below.

## Historical status — 2026-08-29

Last updated: 2026-08-29, Australia/Sydney.

Current gate: `G2_PSVR2_OPENXR` — **implementation can proceed; physical headset qualification is pending because the HMD is currently disconnected**.

Most recently passed gate: `G1_PROJECT_BASELINE`, using artifact
`island-6a94452fb58f8072` and UE 5.8.2.

## Latest merged scene proof (Windows)

- `main` and `origin/main` both resolve to
  `03cd946141bfedf073d4a6c63478f022a6769bc9`; Git LFS 3.7.1 completed the
  corresponding pull.
- The immutable `island-6a94452fb58f8072` bundle was revalidated and imported
  into `/Game/SeaplaneVR/Maps/L_Island`: 152 generated Unreal assets, 971 level
  actors, 862 representative authored foliage placements, and 47 hidden
  complex-as-simple collision actors.
- The corrected eight-material graph compiles with authored terrain textures,
  normal/roughness inputs, foliage/prop colours, translucent water, and an
  unlit deterministic sky backdrop.
- `L_Island` entered Play-In-Editor in 0.242 seconds using
  `SeaplaneVRGameModeBase`; the live session contained zero errors, fatals,
  failed ensures, or failed assertions.
- Blender 5.2.1 LTS rendered the latest `Island_Master.blend` at 800×600 with
  Cycles/16 samples. Blender and Unreal Editor were left open and responsive.
- Machine-readable details and SHA-256 proof hashes are in
  `renders/proof_2026-08-29/scene_sync_evidence.json`.

## Worktree preservation snapshot

The implementation started from branch `main` at commit
`b0547a4ec791be68fc1c6187b7ed3a28e1e23a4f` with a dirty worktree. Existing
user-owned changes were not discarded. `git status --short --branch` showed:

- modified Blender backup/geometry metadata and Python cache files;
- untracked rendering tools, handoff/run-state files, Blender render helpers,
  the implementation plan, final-validation/flyover output, and a large set of
  render iteration directories;
- no pre-existing Unreal project.

Always run `git status --short --branch` before a gate and preserve unrelated
items. Runtime scripts target only their declared generated artifact directory.

## Verified local toolchain

| Item | Observed value |
|---|---|
| Host | macOS 26.6.2, Apple arm64 |
| Blender | 5.2.0 LTS, build `fbe6228777e7` |
| Blender Python | 3.13.13 |
| Blender NumPy | 2.3.4 |
| Shell Python | 3.9.6 |
| Git LFS | 3.7.1 |
| Unreal Editor | Not installed on this Mac |

## Gate state

| Gate | State | Evidence / next action |
|---|---|---|
| G0 Source truth | Passed | Current immutable artifact `island-6a94452fb58f8072`; 43 hashes validated; 22 sectors; 3,437,477 render triangles; single-world sheet reviewed |
| G1 Packaged shell | Passed | UE 5.8.2 build; 4/4 editor tests; 4/4 packaged tests including Chaos lifetime; D3D11/SM5 packaged launch exited cleanly; manual review found zero project-owned warnings/errors |
| G2 PSVR2 OpenXR | In progress / hardware pending | SteamVR 2.16.7 is the active OpenXR runtime and both Sense controllers are present; the PS VR2 HMD is disconnected, so stereo/pose/input/haptic proof still requires a connected headset |
| G3–G17 (historical snapshot) | Not started as of 2026-08-29 | Current work follows GAME-RUNBOOK; see GAME-STATE |

## Current external gate blockers

- Aircraft creator/store/license/attribution are unknown. Local development may
  continue, but `G6_AIRCRAFT_GAME_ASSET` and any distributable build remain blocked.
- The Windows implementation host is available and G1 is accepted. Physical
  PSVR2 validation remains unavailable until the headset is connected; this
  blocks only the hardware observations in G2, not island import or gameplay
  implementation.
- `BuildScripts/ProbePSVR2Host.ps1 -RequireHmd` now makes the physical G2
  prerequisite executable. Its latest evidence passes SteamVR-as-OpenXR and
  both Sense controllers, but fails solely because no PSVR2 HMD/adapter PnP
  candidate is present; recent SteamVR logs end in
  `VRInitError_Init_HmdNotFound`.

## G1 local scaffold evidence

- Accepted on Windows at commit `03cd946141bfedf073d4a6c63478f022a6769bc9`.
  Automated evidence is in
  `Saved/Gates/G1_PROJECT_BASELINE/g1_automated_evidence.json`; the complete
  warning classification is in `g1_manual_log_review.json`.
- The packaged executable SHA-256 is
  `9ecd55604c0d379e61239db6051008d9f34785add912b5def0ccdc89c3e213cd`.
- D3D12 was rejected on NVIDIA driver 560.94 by six PSO creation failures.
  D3D11/SM5 is now the default and completed editor tests, packaged tests, and a
  bounded desktop launch without RHI errors. SM6/D3D12 remains available for a
  later driver-qualified override.

- `unreal/SeaplaneVR/SeaplaneVR.uproject` declares the runtime, early
  `PostConfigInit` OpenXR diagnostics, and Development/Test-only test modules.
- OpenXR is enabled; legacy SteamVR, Oculus, WMR, eye-tracking, and unused hand
  tracking plugins are explicitly disabled.
- Forward/DX12/MSAA/Instanced Stereo, synchronous Chaos substepping, comfort
  post-process disables, packaging maps, Enhanced Input classes, and logging
  categories are source controlled.
- Engine-validated PowerShell wrappers cover editor build, Automation, Win64
  packaging, packaged Gauntlet/TargetAutomation, and diagnostic launch.
- `BuildScripts/ProveG1.ps1` now owns the ordered G1 automated path and emits
  machine-readable evidence only after required maps/artifacts, editor and
  packaged Smoke (including Chaos lifetime), Win64 packaging, a bounded clean
  process exit, and high-confidence packaged-log scanning all pass.
- Engine-independent scaffold validation passes with zero errors. The only open
  local warning is the intentional absence of UE-generated `.umap` assets.
- The actual map packages are loaded by Automation and checked for
  `WorldToMeters=100`. `SeaplaneVR.Smoke.ChaosLifetime` now implements the
  one-body mass/COM/principal-inertia, constraint, substep, fence, teardown, and
  body-recreation regression in Development/Test only; selected-engine execution
  remains pending and is not represented as passed by the API audit.
- Local engine-independent coverage is 12 passing unit tests plus a passing
  scaffold validator and a passing final runtime-bundle validator.
- Early `IOpenXRExtensionPlugin` registration and session/profile lifetime
  scaffolding are present. The snapshot preserves runtime/system identity,
  supported extensions, recommended stereo view sizes, and human-readable left
  and right interaction-profile paths; compilation and runtime callbacks require
  UE 5.8.2 on Win64 before they can be accepted.

## G0 evidence

- Artifact: `artifacts/island/island-893c4f9c0ecbbba7/`
- Manifest/schema/hash command: `python3 scripts/validate_runtime_bundle.py artifacts/island/island-893c4f9c0ecbbba7`
- Re-run result: `RUNTIME_EXPORT_ALREADY_VALID island-893c4f9c0ecbbba7`
- Island bounds: `[-109.8803, -90.2634, -42.3602]` to
  `[120.6292, 184.0502, 62.6565]` metres.
- Seabed bounds: `[-250.0, -242.7680, -45.9635]` to
  `[250.0, 257.2320, 1.5154]` metres.
- Render arch clearance: 16.527 m centre height; 16.240 m span at Z=3 m.
- Aircraft-safety arch clearance: 16.531 m centre height; 29.858 m low safety span.
- Placements: 20,260 foliage instances plus 45 shore rocks; CSV counts finite
  and exact; 41 source variants exported.
- Props: 22 pier meshes (required gameplay), two tent and two umbrella meshes
  (optional decorative), with separate intentional collision roles.
- The six-view sheet uses base `P`, one view-independent material state, and no
  camera-specific geometry, visibility, or scale mutation.
- Superseded generated builds were moved recoverably to
  `/Users/samdonegan/.Trash/seaplane-vr-superseded-runtime-20260828`.
