# First native navigation import: bounded correction

`nav-first-2` failed its original strict source-bounds check after saving only
`SM_NAV_EntranceCliffs`. The original failure remains FAIL. Its package, native
LOD0 bytes and receipts are preserved by root under `failed-nav-first-2`; the
new fixed `nav_first_2_recovery.json` pins their exact hashes. No source FBX,
profile geometry, expected coordinates or tolerance is changed.

Both captured streams contain 2,745 triangles. Expected bounds are
`[-12400,25424.623,1067.800]..[12200,36400,3899.406] cm`; the observed bounds are
`[25424.623,-12200,1067.800]..[36400,12400,3899.406] cm`. The difference is a -90°
yaw: actual `(x,y,z)=(expected_y,-expected_x,expected_z)`. It is not a scale error.

`check_first_failure.py` verifies the bound failed binary and all saved source
pins. Applying +90° to positions and normals in temporary host arrays gives zero
corner-position error, correct topology, both UVs and serialized FBX normals;
maximum color error is below 3.3e-8 for both CPU and GPU representations. These
are analytical consequences of the failed import, not a corrected import PASS.

## Two source corrections

1. Use `bake_meshes=False`, `bake_pivot_meshes=True`, matching the accepted L1
   import convention. All navigation FBX Model transforms/pivots are already
   identity; world placement is in the vertices except the deliberately local
   hinge geometry. `InterchangeGenericAssetsPipelineSharedSettings.h:97–103`
   documents that BakeMeshes applies the scene-instance hierarchy transform.
   `InterchangeMeshHelper.cpp:995+` applies `GetCustomGlobalTransform` only for
   BakeMeshes. The FBX scene-axis conversion supplies the unwanted -90° global
   rotation; it must not be baked into this already positioned source geometry.
   Keep zero import offsets, scale 1, all original profile axes/bounds and every
   LOD check. Do not apply a compensating actor yaw or alter global translator
   preferences.
2. Correct the host verifier's winding convention. UE
   `FbxConvert.h:134–147` converts positions and directions to `(x,-y,z)`;
   `FbxMesh.cpp:1021+` reads corners in their serialized order and
   `FbxMesh.cpp:1284+` passes that order to CreateTriangle. The previous verifier
   incorrectly imposed another reversal for a right-handed cross product.
   The corrected check compares the reflected source triangle in its original
   order. Cyclic corner/triangle reorder is allowed; an actual reversal still
   fails. Neither runtime indices nor source faces are changed.

## Exact partial recovery

Recovery is limited to the sole `SM_NAV_EntranceCliffs.uasset` with SHA256
`8ca15c159e8a94cb0d57936752dd97c90e271c5b1f56cbd900ce943270a7ca39`, empty navigation
provenance, four LOD counts 2745/1371/685/283 and the original failed receipt.
A fresh native readback must match the pinned bad binary SHA256
`e446ee868f2d17984cdbf0de33b3a4885c3057426e1eafab58486511d2bfb161` and its exact
rotated bounds. The recipe checks package referencers with load-to-confirm and
all live world StaticMeshComponents before a single checked delete/reimport.
Any external reference or other destination file/asset refuses recovery.

All four failure archive files and the recovery plan are included in the
recipe's source snapshot and rechecked before provenance stamping. The bad
package and archive hashes are rechecked immediately before deletion. Deletion
must leave the destination empty; the normal corrected import then runs and
must pass its exact names, LODs and native bounds checks. Native receipts remain
pending host verification. Root's fixed MCP input snapshot should also include
the recovery plan and its four archive entries.

The first corrected six-asset batch and a fresh-process no-op repeat remain
required. No imported geometry, look, collision-channel or gameplay PASS is
claimed by this source correction.
