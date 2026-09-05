# Current native patch: dedicated foliage class

Apply **this folder's `foliage-pilot-dedicated.patch`** after review. It adds only
`SeaplaneFoliagePilotAuditLibrary.h/.cpp` to the tests module. It does not change
the existing navigation helper, its UFUNCTION or any of its107 import source pins.
The parent folder's `foliage-pilot-native.patch` is historical and must not be applied.

The callable class is `unreal.SeaplaneFoliagePilotAuditLibrary`, method
`export_foliage_pilot_mesh_readback(mesh,lod,run_id)`. Exact two-object scope,
NAVRDB01/FLGMAT01 format and read-only behavior remain as described in the parent
README. The implementation deliberately duplicates the small readback routine to
preserve the existing navigation source proof. It has not been built or run.
