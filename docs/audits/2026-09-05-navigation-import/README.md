# Separate navigation asset import preparation — 2026-09-05

This source candidate targets A's frozen `bundle-final2`, profile
`island-nav-900x30-runtime-v1`, revision `uv2-normalfix2`, at source commit
`3b94912f266115060769f197e9abc6328402ca22`. The producer runtime profile is pinned
to SHA256 `7908d1c39fe4847d0f45cb2f6b6620462b8c3218b8ec26cfb498a1654c7d0c11`
and saved blend to `2aabed0fb74245bd38cca73bbb3821cd17098b7b9e6f2938d9d299b79124de56`.
The checked import profile binds 889 files and has SHA256
`80609458f2186afdeadc361b0d5e57240cb8a3424464083d422b9ea7104bf42d`.
No Unreal import, map, navigation, graphics, physics, XR or performance PASS is
claimed by this preparation.

## Scope and inventory

The fixed destination is `/Game/SeaplaneVR/Island/NavRuntime_V1`. The old island,
its hardcoded22-sector/138-actor importer, materials, and accepted level remain
unchanged. There are107 StaticMesh assets:23 terrain renders with four explicit
LODs each,13 dock renders,36 COLQ traversal-query surfaces and35 COLV aircraft
safety surfaces. The coarse COLV InteriorCliff02 is intentionally not split with
the two detailed render/query sectors; names derive from the new source profile.
There are176 FBX files including69 extra LODs; no automatic LOD reduction or
foliage enlargement is performed. Asset names derive from the saved equal
Geometry/Model names, not filenames substituted after failure.

The two moving dock renders, and their separate query/safety meshes, retain
hinge-local geometry. Their reviewed placements are carried in the import profile
for later scene authoring. Other world geometry has its position baked into local
vertices and uses origin0. The file vertices are already centimetres. The importer
uses scale1, zero offsets and the declared FBX coordinate system; native readback
must match expected `(100*x,-100*y,100*z)` from source metres. It never applies
placement during asset import or introduces a second100scale/Y reflection.

COLQ/COLV are separate ordinary meshes, not UCX convex helpers. Only their asset
complexity is set to UseComplexAsSimple. Later actors must implement the explicit
profile channel contracts: hidden/nonsimulating query-only COLQ blocks
Pawn/Visibility/VRHand; hidden/nonsimulating query+physics COLV blocks
AircraftBody/PhysicsBody. Render components must have NoCollision. This import
does not author or prove component collision, moving gangway safety or boarding.

## Integration order

1. Stage the frozen complete bundle at
   `artifacts/navigation/island-nav-900x30-runtime-v1`. Keep runtime-profile,
   saved/source/repair/verification JSONs, all exports JSONs, persisted NPZs,
   source-normal NPZs, required serialized-FBX-normal NPZs, and all FBXs. The
   saved blend is also hash-checked. Revalidate the checked profile after staging:

   ```powershell
   python scripts/game/navigation_import_profile.py --bundle artifacts/navigation/island-nav-900x30-runtime-v1 --output scripts/game/navigation_profiles/island_nav_runtime_v1.json
   ```

2. Merge only the new native audit header/source and the four-line editor
   dependency addition in SeaplaneVRTests.Build.cs. Preserve G's existing Chaos,
   Json, HeadMountedDisplay and other dependencies. Build the editor target and restart before native
   Python class access. `USeaplaneNavigationAuditLibrary` is an ordinary reflected
   audit library, not a new arbitrary code execution endpoint. It only accepts
   meshes from the separate navigation destination, waits for that mesh's build,
   and writes fresh binary facts beneath `Saved/NavigationImport/<run-id>`.

3. Root owns the reviewed native MCP builder entrypoint. Register the new recipe
   `scripts/game/import_navigation_runtime.py` with its profile, helper sources,
   and all profile-declared bundle inputs in the builder's input snapshot. Invoke
   `main(names, run_id)` or supply `SEAPLANE_NAV_IMPORT_ASSETS_JSON` and
   `SEAPLANE_NAV_IMPORT_RUN_ID`. It requires1–8 explicit canonical names and a new
   ASCII run ID; invoke serially. Start with one terrain, one hinge-local dock
   render and their COLQ/COLV counterparts before continuing the fixed inventory.
   Native compiler facts, source/recipe hashes and per-package hashes belong in
   the enclosing MCP execution receipt; no CLI/editor launch is supplied here.

4. Import settings keep the parts separate, use explicit LOD FBXs, preserve
   imported normals, require full-precision UVs, disable UV generation/Nanite/
   automatic collision, and skip material/texture creation. Existing source slot
   names are checked; root will later bind the reviewed materials. A collision
   importer placeholder UV/default material is distinguished from authored data.
   Save each modified package explicitly. Existing packages must have matching
   source profile/stage metadata; an unbound partial package is preserved and
   refused for automatic reuse. Unrequested destination packages must remain
   byte-identical. An import failure never renames or silently replaces assets.

5. Native receipts are deliberately
   `SCOPED_NATIVE_READBACK_COLLECTED_HOST_VERIFICATION_PENDING`, not PASS. Complete
   the independent host comparison using the receipt written by the recipe:

   ```powershell
   python scripts/game/verify_navigation_import.py --bundle artifacts/navigation/island-nav-900x30-runtime-v1 --profile scripts/game/navigation_profiles/island_nav_runtime_v1.json --receipt gates/navigation_import_<run-id>.json --output gates/navigation_correspondence_<run-id>.json
   ```

   This verifies fresh source/package/readback hashes and exact requested scope,
   actual triangle correspondence/multiplicity/winding,0.02cm coordinate tolerance,
   both UV channels at every triangle corner (2e-6 tolerance), and source/render
   mask values. Required serialized-FBX normals are compared per corner; authored
   pre-export normals must not substitute for them. CPU-source and actual render
   data are distinct streams. A complete107-asset audit must still follow the
   bounded import batches, plus a save/reopen check; a partial receipt cannot
   establish full inventory acceptance.

## UV, normal and mask interpretation

UV0 is authored world-planar material sampling; UV1 is the separately repaired
atlas. The UE FBX importer flips V to `1-v` for DirectX; the verifier accounts for
exactly this convention. Full precision is required to avoid collapsing small
UV1 fallback islands. The source's overlap-free claim does not establish acceptable
lightmap density/distortion or static-bake quality. No UV re-authoring occurs here.

The final source-normal repair leaves geometry/UV/masks/pivots unchanged. A's
measured source-to-FBX normal differences mean the strict imported-normal target
must come from the serialized FBX, not a Blender source-normal approximation.
Native readback always checks finite unit source normals. Exact normal
correspondence requires the bound serialized-normal files for every imported LOD.

Terrain MASKS channels are numeric material data. Limestone A is sediment,
not ambient occlusion; sand A is sand. No color-space “repair” is performed:
UE5.8.2 `FbxMesh.cpp:1070–1079` and `UfbxConvert.h:58–66` quantize source RGB to8bit
and decode it into MeshDescription via FLinearColor(FColor). Later
`MeshBuilder/Private/StaticMeshBuilder.cpp:1706–1708` applies ToFColor(true), restoring
the source byte values in the GPU buffer. The verifier checks both representations
and linear alpha independently. Directly writing linear mask numbers into the
intermediate MeshDescription would introduce another gamma conversion. GPU mask
accuracy is limited to1/255 quantization; shader/material interpretation remains
root's subsequent integration task.

## Focused host checks

`python docs/audits/2026-09-05-navigation-import/check_host.py` passes20 host controls:
triangle/corner reordering and valid color-space representations are accepted;
100x scale, second Y reflection, reversed winding, changed topology/UV/masks/
normals, corrupt binary streams and escaping paths are rejected. These use a
synthetic fixture and do not substitute for the actual engine readback. Native
compilation, first import behavior and save/reopen checks remain untested here.
