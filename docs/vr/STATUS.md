# VR implementation status

Last updated: 2026-08-28, Australia/Melbourne.

Current gate: `G1_PROJECT_BASELINE` — **blocked awaiting target Windows PC execution**.

Most recently passed gate: `G0_SOURCE_TRUTH`, build
`island-893c4f9c0ecbbba7`.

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
| G0 Source truth | Passed (local/source) | 43 artifact hashes validated; 22 sectors; 3,437,464 render tris; 469,781 collision tris; zero loose/zero-area faces; single-world sheet reviewed |
| G1 Packaged shell | Blocked (external execution) | Source and proof runner are ready; no generated maps, Win64 compile/package, Chaos run, log evidence, or clean packaged launch exists yet |
| G2 PSVR2 OpenXR | Not started | Physical headset gate on Windows; cannot be passed from macOS |
| G3–G17 | Not started | Follow the implementation plan in order |

## Current external gate blockers

- Aircraft creator/store/license/attribution are unknown. Local development may
  continue, but `G6_AIRCRAFT_GAME_ASSET` and any distributable build remain blocked.
- Unreal Engine/Windows/PSVR2 hardware tests are unavailable on this Mac. The
  engine-independent G1 source work is exhausted: as of 2026-08-28 there are no
  generated `.umap`/`.uasset` files, no `Saved/Gates/G1_PROJECT_BASELINE`
  evidence, and no Unreal installation on this host. The strict scaffold
  validator fails only on the eight required binary maps. Run the Windows
  handoff and return its evidence before G1 can be accepted or G2 can begin.

## G1 local scaffold evidence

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
