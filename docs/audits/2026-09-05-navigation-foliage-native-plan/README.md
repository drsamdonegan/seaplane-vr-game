# Native foliage handoff — source plan only

The frozen source supports a bounded new foliage stage for
`/Game/SeaplaneVR/Maps/L_IslandJourney_V1`: duplicate exactly 21 existing native
LOD0 meshes into a separate destination, attach the 63 reviewed lower LODs, then
create exactly 21 HISM actors containing the existing 18,367 transforms. No source
geometry, placement, main-checkout asset or engine session was changed by this task.
This plan does not pass visual quality, runtime performance or collision acceptance.

`native-contract.json` is the generated, source-bound handoff. It names every FBX,
serialized NPZ, CSV, destination, material role, all-LOD bounds and per-LOD triangle
count by material slot. It also pins the 21 current original packages, BP_VegHISM
and the two existing material instances checked read-only on disk. It is a proposed
integration contract, not an executable engine recipe or a current production-map audit.

## Exact inventory

For every name below, the existing object is
`/Game/Generated/Island/Foliage/<name>.<name>` and the proposed derivative is
`/Game/SeaplaneVR/Island/FoliageRuntime_V1/<name>.<name>`.
The generated JSON enumerates all 42 full paths and original byte hashes.
LOD0 geometry is cloned; the original `.uasset` bytes remain unchanged. A clone's
package bytes necessarily differ and must not be claimed identical to its source.

| Prototype name | Instances | LOD0 | LOD1 | LOD2 | LOD3 |
|---|---:|---:|---:|---:|---:|
| SM_Veg_broadleaf_a_00 | 1241 | 5814 | 2396 | 1572 | 330 |
| SM_Veg_broadleaf_a_01 | 1311 | 5932 | 2432 | 1580 | 314 |
| SM_Veg_broadleaf_a_02 | 1294 | 5910 | 2434 | 1566 | 326 |
| SM_Veg_broadleaf_a_03 | 1301 | 5700 | 2349 | 1520 | 330 |
| SM_Veg_broadleaf_a_04 | 1314 | 6136 | 2514 | 1650 | 304 |
| SM_Veg_broadleaf_a_05 | 1327 | 5898 | 2418 | 1548 | 304 |
| SM_Veg_broadleaf_b_00 | 1117 | 5156 | 2110 | 1336 | 288 |
| SM_Veg_broadleaf_b_01 | 1118 | 5078 | 2102 | 1354 | 330 |
| SM_Veg_broadleaf_b_02 | 1150 | 5046 | 2088 | 1344 | 338 |
| SM_Veg_broadleaf_b_03 | 1111 | 5032 | 2072 | 1318 | 302 |
| SM_Veg_broadleaf_b_04 | 1110 | 5302 | 2191 | 1404 | 326 |
| SM_Veg_broadleaf_b_05 | 1079 | 5066 | 2075 | 1324 | 294 |
| SM_Veg_broadleaf_rim_00 | 437 | 5646 | 2318 | 1486 | 308 |
| SM_Veg_broadleaf_rim_01 | 436 | 5728 | 2339 | 1496 | 306 |
| SM_Veg_broadleaf_rim_02 | 424 | 5708 | 2342 | 1508 | 310 |
| SM_Veg_broadleaf_rim_03 | 429 | 5746 | 2347 | 1528 | 284 |
| SM_Veg_broadleaf_rim_04 | 459 | 5756 | 2351 | 1500 | 290 |
| SM_Veg_broadleaf_rim_05 | 445 | 5614 | 2316 | 1506 | 336 |
| SM_Veg_small_tree_00 | 419 | 3014 | 1264 | 840 | 222 |
| SM_Veg_small_tree_01 | 440 | 2836 | 1182 | 752 | 210 |
| SM_Veg_small_tree_02 | 405 | 2906 | 1221 | 800 | 214 |

Triangle-instances if every tree uses the same LOD: 98,803,764 / 40,647,119 /
26,213,522 / 5,645,172. These are conservative geometric workload totals, not GPU
triangles actually drawn, frame times or draw calls. Shadows and stereo add work.
The source keeps 2–4 named material slots per prototype (63 used sections at LOD0).
Do not collapse distinct leaf slot names merely because they share one material instance.

## Prerequisites before any native mutation

1. Register one reviewed fixed-operation foliage toolset through the existing project
   Python MCP mechanism. Suggested operations: `PREFLIGHT`, `IMPORT_LODS`,
   `COLLECT_LODS`, `PLACE`, `AUDIT`; fixed source/profile paths, safe unique run IDs
   and an explicit subset of the 21 names only. This is a proposed interface, not a
   currently registered tool. Bind the recipe, helper, native module, source inputs,
   material parent dependency closure and tunables in every receipt. Root must add
   the reviewed foliage policy to `game_tunables.json` and toolset input hashing.
2. The existing native `ExportNavigationMeshReadback` rejects this foliage namespace
   and the original `/Game/Generated` namespace. Add a focused foliage entry point
   or exact 42-object allowlist around the shared collector; do not widen it to all
   `/Game`. Keep NAVRDB01 source/render streams. Add source triangle→polygon-group
   imported material name and render triangle→section/material index evidence in
   the corresponding stream order. Counts and slot names alone cannot detect bark
   assigned to leaf triangles. A new UFUNCTION requires build, tests and editor restart.
3. Preflight actual reflected Python methods and the current source import data on
   the cloned mesh. `import_lod` delegates to Interchange when the format is supported;
   it may inherit base import pipelines. Read and bind those pipeline transforms and
   normal/material/collision settings. Do not paste the navigation builder's special
   pivot settings blindly or allow old import scale/rotation to affect these identity
   lower-LOD FBXs. Missing source files are an error before calling `import_lod`,
   because the native helper otherwise attempts an inherited filename fallback.
4. Add stage-specific actor inventory comparison. R confirmed the base assembled
   recipe expects 266 editable + 7 supplemental actors; with this stage it must be
   exactly 287 + 7. The assembled production checkpoint still needs a fresh actual
   audit and saved map hash. Do not use the old 300-actor source audit as that checkpoint,
   or run the unchanged base audit after placement and ignore its extra-actor failures.

## Bounded native sequence

1. Inspect exact current map, dirty packages, running PIE, source mesh paths and source
   package hashes. Finish pending mesh compilation. Require every source mesh to have
   one LOD and the expected geometry/material identities; require derivative targets
   absent, or exact prior source-bound ownership receipts for an explicit resume.
   No destination-wide resolution, primary FBX reimport or asset cleanup is needed.
2. Pilot `SM_Veg_broadleaf_a_00` only. Collect original LOD0 native corners, materials,
   collision and bounds. Duplicate to its one fixed derivative path; check returned
   object type/path and collect clone LOD0 before adding LODs. Use `import_lod` in order
   1,2,3 with the exact bound filenames and require the returned index, actual LOD
   count, source filename and native geometry correspondence after each call.
3. Lower FBX vertices are already centimetres; apply Unreal Y reflection once, with
   no extra 100x scaling. Use the bound **serialized** arrays for positions, triangle
   membership, normals and material indices. Preserve explicit per-LOD normals; disable
   generated lightmap UVs and auto reduction, and read back actual settings. Sources
   contain no UV or color layers; a native all-zero placeholder UV may be recorded
   explicitly, but unexpected authored channels cannot be silently accepted.
4. Preserve LOD0 via original→clone native stream comparison before and after every
   lower import/settings change. Source LOD0 NPZ normals are original polygon loops,
   not triangulated corner arrays: a_00 has 17,322 normals against 5,814 triangles.
   They are finite/unit, but zipping them to the triangles is incorrect. Lower LOD
   serialized arrays do contain exactly three normals per triangle.
5. Resolve every section using imported slot names and exact triangle membership.
   Assign `MAT_Bark` to `MI_Bark_Island`; the three `MAT_Leaf_Broadleaf*` identities
   map to `MI_Leaves_Mid`. Original native mesh defaults are WorldGrid; the old world
   obtains its appearance from HISM overrides. Set both derivative defaults and HISM
   overrides by verified names, not numeric assumptions. Reject unknown/merged roles.
   Any unanticipated material/texture package creation stops the batch.
6. Set the proposed four screen sizes `[1,.15,.05,.01]` from bound config and read
   back all four values; Unreal disables auto screen calculation internally. These
   are untested starting values. LOD3 is a blocky solid crown candidate, reserved for
   a screen diameter at most 1%; there is no accepted billboard/impostor fallback.
7. Read native base bounds, existing extensions and extended bounds. Compute only the
   necessary positive/negative per-axis extensions to contain the union of all LOD
   geometry, with a recorded numeric tolerance. LOD1 extends up to 5.450153cm beyond
   LOD0; assuming unchanged bounds can clip it. Python can inspect reflected extension
   properties, but the C++ setters and CalculateExtendedBounds are not UFUNCTIONs.
   Prove `set_editor_property` updates them correctly, or use a narrow native helper.
   Record actual base/extended results and verify all source/render corners are inside.
8. Save the derivative explicitly; a failed save or incomplete readback is a failure.
   Fresh-editor collect and host comparison must pass on the pilot before repeating
   for the other 20 prototypes in bounded batches (at most seven names per call).
   Collect originals again and compare their disk hashes and native LOD0 streams.
9. Only then place the source-bound 21 HISM actors in the freshly verified production
   map. Labels are `NAV_Veg_<prototype>`; stable identity tags are exactly
   `navruntime:foliage:<prototype>`. Engine-generated object paths are recorded, not
   invented. Reject duplicate tags, wrong world, unexpected children/components or
   partial prior instances. These identities do not collide with R's `NavRuntime_`
   static labels / `navruntime:asset:` tags.
10. Use existing BP_VegHISM, pre-load all 21 meshes/materials and require exactly one
    HISM component per actor. Actor and component transforms are identity. Add each
    CSV's ordered transforms once, world-space: position `(100x,-100y,100z)` cm,
    quaternion `(-qx,+qy,-qz,+qw)`, scale `(1,1,1)`. No variant selection, scatter
    randomization, terrain re-sampling or tree enlargement. Use the bound nonzero
    `instancing_random_seed=42173` for deterministic material PerInstanceRandom.
    The observed UE Python Transform constructor accepts a Rotator, so convert the
    reflected quaternion through `.rotator()` and verify equivalent orientation.
11. After adding instances, apply and read back shadow, named NoCollision profile,
    collision-enabled NoCollision and cull properties; existing inherited BP writes
    can be overwritten during instance addition. The proposed hard end-cull is 1500m,
    with start=0; compare against end=0 disabled control. Existing leaf shader source
    has no PerInstanceFadeAmount, so there is no fade claim. Any future fade shader
    is a separate reviewed material change. Read actual instance/cluster bounds after
    the tree build finishes, and require containment of the transformed per-mesh
    all-LOD union for every instance. Missing asynchronous cluster readiness is pending,
    not a zero-bounds success.
12. Read all 18,367 instance transforms in CSV order with `get_instance_transform(i,
    True)`. Compare positions within a declared float tolerance (proposed .02cm),
    unit scales and quaternion orientation up to sign (proposed .001 degrees). The
    expected pose digest binds source values; it is not compared byte-for-byte to
    native float/Rotator output. Save, reopen in a fresh editor and repeat all actor,
    component, material, instance, cull and bounds readback. Protect the entire base
    actor inventory and all non-foliage package hashes. Return source correspondence
    only; then run fixed native views/LOD transitions and PSVR2 performance separately.

On a partial import/placement failure, preserve its receipt and saved derivative
packages/map; do not append instances or automatically delete a destination. Resume
only from exact owned state or restore the archived pre-stage map through the normal
reviewed recovery operation. Hide-first retirement of old foliage belongs to the base
navigation scene assembly; this stage does not touch the original L_Island actors.

## Installed source and reusable helpers

Paths below are in G unless prefixed UE, which means the installed UE_5.8 Engine.

| Evidence | Relevant interface or restriction |
|---|---|
| `scripts/game/build_island_level.py:819,832,920,947` | Transform adapter, preloading, add_instances, inherited-property ordering |
| `scripts/game/foliage_material_slots.py:52,75` | Exact named slot resolver and native static-material fields |
| `scripts/game/import_navigation_runtime.py:87,213,220` | Native collection, sequential import_lod, screen sizes; navigation-specific wrapper must not be reused wholesale |
| `scripts/game/verify_navigation_import.py:17,33,73` | NAVRDB01 reader and triangle/corner correspondence; adapt explicit cm inputs and add loop_vertices, do not double-scale |
| `scripts/game/import_cockpit_close.py:190,209` | Native get_lod_material_slot section summary; insufficient by itself for polygon membership |
| `unreal/SeaplaneVR/Source/SeaplaneVRTests/Private/Audit/SeaplaneNavigationAuditLibrary.cpp:40,67,82` | Restricted asset prefix; NAVRDB01 schema; exact source triangle iteration order |
| `UE/Source/Editor/StaticMeshEditor/Public/StaticMeshEditorSubsystem.h:120,168,177,466` | ImportLOD, screen size read/write, section material slot |
| `UE/Source/Editor/StaticMeshEditor/Private/StaticMeshEditorSubsystem.cpp:641,1059` | Synchronous import, inherited-filename fallback, auto screen size disabled |
| `UE/Source/Editor/UnrealEd/Private/FbxMeshUtils.cpp:189` | ImportLOD chooses Interchange ImportCustomLod when translator supports source |
| `UE/Plugins/Editor/EditorScriptingUtilities/Source/EditorScriptingUtilities/Public/EditorAssetLibrary.h:175` | Reflected DuplicateAsset(source,destination) |
| `UE/Source/Runtime/Engine/Classes/Engine/StaticMesh.h:1507,1519,1535,1547` | Reflected bounds fields; non-UFUNCTION setters |
| `UE/Source/Runtime/Engine/Private/StaticMesh.cpp:5418,7285` | Property-change bounds update and base-plus-extension calculation |
| `UE/Source/Runtime/Engine/Classes/Components/InstancedStaticMeshComponent.h:187,275,338,443` | Deterministic seed, AddInstances, GetInstanceTransform, SetCullDistances |
| `tools/unreal_art/build_leaves2.py:24,36,55` | World-position/PerInstanceRandom color, current source has no fade expression or WPO output |

## Host validation performed

Run from A with host Python 3.12 and NumPy:

```powershell
python -B docs/audits/2026-09-05-navigation-foliage-native-plan/make_contract.py
python -B docs/audits/2026-09-05-navigation-foliage-native-plan/selftest.py
```

The generator checks all frozen CSVs against saved Blender instance readback,
all 63 FBXs and serialized NPZ hashes, 21 LOD0 arrays, exact package/slot mapping,
finite/unit normals, material-index bounds, triangle counts and all-LOD AABBs. The
22 controls include wrong units/reflection, enlarged trees, malformed quaternions,
unknown instance/prototype/material, stale hash, escaped path, zero normals and
extra source-channel negatives. `host-verification.json` records the exact output
hash. No engine API, native import, HISM, collision, save/reopen, render or performance
test was executed in this task.
