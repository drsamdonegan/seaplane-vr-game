# Close-cockpit derivative import source — 2026-09-05

Prepared in isolated B against retained Blender source A `c74606e`, copied to G in
`e7bdd19489f54711c0815ca1f42ba26a96950cf1`. No Unreal/Blender/MCP call, shader compilation,
import, render or product gate was executed by this source task.

The fixed recipe is `scripts/game/import_cockpit_close.py`, with standard-library
contract `cockpit_close_profile.py`. Register this exact file through the existing
fixed MCP builder mechanism. It must run in the loaded UE5.8 project, stopped and clean.
It creates only `/Game/SeaplaneVR/Aircraft/CockpitClose_V1`: five canonical StaticMesh
packages (`CockpitWell`, `Panel`, `Seat`, `Stick`, `Throttle`) and eight `M_Cockpit_*`
Material packages. It never edits a map, Blueprint, old mesh, query collider, anchor,
socket or control. Baseline32 packages and all existing Aircraft/Fixtures/Maps/Journey
input package inventories are hashed before and after.

## Fixed source and transforms

The contract validates 17 exact input hashes rooted at
`docs/audits/2026-09-05-cockpit-close-visual`. Candidate SHA256:
`5d785f3ab41a5b107eadebc6998794f102c92db1e0155a132b2ca0c2b9ccb544`.
Saved blend, exporter, candidate/export reports, source material configuration, all five
FBXs and their five expected NPZ arrays are bound. LFS pointer files are refused.
The seven metadata/source pins are `candidate.json`, `cycle-3/candidate.json`,
`cycle-3/exports.json`, `cycle-3/export-verification.json`,
`cycle-3/S21_CloseCockpit.blend`, `source-versions/cycle-3-visual.json` and
`export_visual.py`; the remaining ten are the five FBX/NPZ pairs under
`cycle-3/exports`. These are already in G's retained source checkpoint above.

Each FBX has identity Model/Geometry transforms and part-local **centimetre** vertices.
The importer uses unit scale, zero import offsets, `bake_meshes=False`,
`bake_pivot_meshes=False`, no mesh combining, no sockets/material/texture/collision import.
Imported normals stay authored; tangents are rebuilt without MikkTSpace because the source
has no UVs. High precision tangent basis is requested. No degenerate removal, generated
lightmap UVs, Nanite or extra LODs. Actual native build settings are read back.

| Part | Triangles | Used sections | Unreal root origin cm | Unreal Hull-relative origin cm |
|---|---:|---:|---|---|
| CockpitWell | 13328 | 5 | (120.0000076294, 0, 87.5) | (120.0000076294, 0, 72.4999990463) |
| Panel | 9697 | 5 | (160, 0, 85) | (160, 0, 69.9999990463) |
| Seat | 3512 | 2 | (90, 0, 25) | (90, 0, 9.9999990463) |
| Stick | 1736 | 3 | (130, 0, 52.4999961853) | (130, 0, 37.4999952316) |
| Throttle | 392 | 2 | (120.0000076294, -45, 55) | (120.0000076294, -45, 39.9999990463) |

Exact values are emitted in the receipt; the table is rounded for reading. Choose one
parent frame when a later derivative assembly is authorized. Do not add origins to
mesh vertices, subtract the Hull's 15.0000009537 cm origin twice, or add another throttle
handedness shift. **Throttle already has Unreal Y=-45 cm.** Stick's object origin, socket
pivot and grip are distinct; this import does not move or redefine any of them.

The eight material roles are PanelPaint, InteriorPaint, Leather, Steel, Dial, Markings,
Red and GripRubber. The initial recipe recreates the exact **linear** base RGB, metallic
and roughness values as three explicitly connected Default Lit opaque PBR parameters.
BaseColor must connect the vector's RGB output. No emissive, opacity, WPO, normal graph
or custom primitive data input is permitted. Every graph is compiled before save and
read back by native material APIs. Blender generated-coordinate noise/bump is **not
ported in this first recipe**; its original values remain in the profile and receipt.
It needs a separate visual/material refinement cycle. No FBX shader-graph equivalence
or AAA material-quality claim is made.
An empty `RecompileMaterial` error array alone does not prove async shader completion.
The recipe also calls native `GetStatistics`, which submits missing jobs and fences
`FinishCompilation` in UE5.8 `MaterialEditingLibrary.cpp:2123–2127`, and requires positive
vertex/pixel instruction evidence. Unavailable counters refuse success. Those compiler
counters are unrelated to measured game/PSVR2 frame-time acceptance.

Bind imported slots by exact name. Actual section indices are translated through
`GetLODMaterialSlot`; all 17 used role identities must match. Seat may retain or prune
its unused Markings slot, but only Leather/Steel may be used by its two sections.
All section collision flags are disabled and read back; no simple shapes or
complex-as-simple mode is allowed. Future visual components must also be NoCollision,
non-simulating and non-welded. The recipe does not create those components.

## Preflight, apply and fresh editor audit

Set these environment keys for the fixed MCP builder invocation:

- `SEAPLANE_COCKPIT_CLOSE_MODE`: `PREFLIGHT` (default), `APPLY`, or `AUDIT`.
- `SEAPLANE_COCKPIT_CLOSE_EVIDENCE`: a new absolute JSON receipt path for every call.

PREFLIGHT loads the actual pipeline stack and exercises every reflected setting/task
property on transient objects. It builds, connects, compiles and checks a transient PBR
material, and reads a baseline StaticMesh/BodySetup/section without changing it. It
requires all needed methods and enums on the running editor. No destination package
is created. Interchange's session FBX feature flag is enabled and recorded. A missing
API/property/compile error fails before persistent asset mutation; no guessed fallback.

APPLY runs the same preflight first, then imports only into an empty destination.
Every current import task must return exactly its one canonical mesh. All meshes and
materials must validate before the explicit save pass. A complete existing destination
is verified without saving. Any partial/unexpected destination refuses mutation; retain
the failure receipt and inspect its actual files/registry/dirty packages before a
separately scoped recovery. There is no automatic replacement, deletion or renaming.

After a successful APPLY, close that editor cleanly, reopen the same project in a new
process, and run AUDIT with a new receipt. Compare editor PIDs and source bindings;
require identical thirteen package hashes, no-op result, unchanged protected package
inventory and no dirty packages. A same-process AUDIT does not prove reload. The recipe
records PID/timestamps and leaves that process distinction explicit for the caller.
Authored metadata binds the stable source profile/material recipe. Runtime DLL/code
hashes are separately checked in each execution receipt, so rebuilding code alone
does not demand recreating unchanged visual assets.

Native summary checks cover canonical paths, one LOD, 28665 triangles total, local
bounds within .02 cm, exact17 section roles, material references and graph values,
disabled section/simple collision, build settings and import-source paths. A zero/one
UV-channel result is allowed because Unreal can supply a placeholder for this UV-free
source. Full source/render corner winding, normals, UV placeholder contents and per-role
triangle correspondence are explicitly **UNVERIFIED**. The existing navigation binary
extractor is restricted to NavRuntime_V1 and is not weakened/reused outside that scope.
A later narrow cockpit native extractor can compare the retained NPZs.

Source-backed installed APIs: `MaterialEditingLibrary.h` expressions/connection/readback
and `RecompileMaterial` (returns compiler errors); `MaterialExpressions.cpp:8019` RGB
output; `StaticMeshEditorSubsystem.h` section slot/collision and build settings;
`StaticMesh.h` reflected LOD/triangle/section/texcoord counts; Interchange
`InterchangeGenericAssetsPipelineSharedSettings.h`; Python `PyCore.cpp:1372` transient
outer default. Source inspection is not runtime API execution.

Host validation ran once:

```text
python scripts/game/cockpit_close_selftest.py --source-root C:/Users/User/Desktop/seaplane-vr-game
```

**25 controls PASS**, including wrong scales/pivots, reused baseline paths/materials,
added collision, missing/duplicate/same-count incorrect section roles and nonfinite
bounds. Three Python files parse. These are pure contract tests, not mocked engine
acceptance. Authored profile identity was
`e606efa5e713dd51559f8fbbd97b3b842bc498e877e7509a4692001f1ae7e071`.

After actual saved/reloaded asset checks, a separately authorized derivative assembly
and a close cockpit native render are still needed. These labels/needles/switches are
static decoration. New visible detail has no updated physical clearance proof; existing
query collision omits these interior/control surfaces. Lower LODs, section cost, PSVR2
stereo performance and overall visual quality remain unmeasured.
