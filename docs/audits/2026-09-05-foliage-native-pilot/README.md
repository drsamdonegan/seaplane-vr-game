# Single-prototype foliage native pilot

This folder prepares source for `SM_Veg_broadleaf_a_00` only. No code in G has
been changed, no engine has run, and no native acceptance is claimed.

The first commit contains `foliage-pilot-native.patch`, exact baseline/candidate
hashes in `native-patch-profile.json`, and complete candidate C++ files in `native/`
for review. `prepare_native_patch.py` refuses any change to its two pinned G
baseline files and only writes this folder. Apply the patch in G after source
review, build the editor target and restart before invoking the new UFUNCTION.
There are no new module dependencies; the patch uses the existing editor-only
MeshDescription/StaticMeshResources includes and adds MaterialInterface's header.

`ExportNavigationMeshReadback` keeps its existing namespace and NAVRDB01 binary
format. The new `ExportFoliagePilotMeshReadback` shares that collector implementation
and accepts only these two exact object paths:

- `/Game/Generated/Island/Foliage/SM_Veg_broadleaf_a_00.SM_Veg_broadleaf_a_00`, LOD0.
- `/Game/SeaplaneVR/Island/FoliageRuntime_V1/SM_Veg_broadleaf_a_00.SM_Veg_broadleaf_a_00`, LOD0–3.

Output uses `Saved/FoliagePilot/<safe runID>/original_...` and `derivative_...`.
Existing files are never overwritten. A partial file remains evidence if a second
write fails. The function is read-only apart from evidence files and waiting for
already-requested mesh compilation. It does not repair, save or mutate mesh assets.

The additional `FLGMAT01` stream is little endian: 8 magic bytes, three uint32
values (source triangle count, render triangle count, static material slot count),
then one uint32 slot index per source triangle followed by one per render triangle.
Orders match the respective NAVRDB01 streams exactly. JSON binds slot indices to
unique ImportedMaterialSlotName values and records section ranges, material paths,
collision flags and native source/render/extended bounds. Missing polygon-group
identities, invalid section ranges, overlaps or uncovered render triangles fail.

Required native review/validation after root integration: compile both entry points;
reject wrong path, wrong LOD and reused runID; verify old navigation readback remains
compatible; exercise the exact original and clone to prove material stream ordering.
Host patch-application checks cannot establish any of those engine outcomes.
