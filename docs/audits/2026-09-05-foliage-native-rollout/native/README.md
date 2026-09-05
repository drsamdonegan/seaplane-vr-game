# Dedicated foliage rollout collector — unbuilt source

Apply `foliage-rollout.patch` only to the reviewed, already built dedicated foliage collector. It changes two `SeaplaneFoliagePilotAuditLibrary` files. The historical `SeaplaneNavigationAuditLibrary` and its 107-import source binding stay unchanged. Existing NAVRDB01 and FLGMAT01 mesh serialization is unchanged.

The mesh whitelist becomes exactly 42 object paths: the 21 frozen original prototypes (LOD0 only) and their 21 `FoliageRuntime_V1` derivatives (LOD0–3). The names are explicit; a same-prefix unknown mesh, wrong destination, nested name or unsupported LOD is rejected.

One new read-only UFUNCTION, `inspect_foliage_hism`, checks only the exact 21 production actor tags, expected source counts, derivative meshes and `L_IslandJourney_V1` editor world. It reports actual registration, asynchronous/tree readiness, built instance/render counts and completed-tree/component bounds containment for every transformed extended mesh bound. It never builds a tree, adds instances or saves. Pending asynchronous work fails explicitly and requires later inspection; an empty tree cannot pass.

The cluster bound calculation follows installed UE `HierarchicalInstancedStaticMesh.cpp:2052–2055` (top node plus translated origin). `GetClusterTreeBounds` itself is protected, so the collector does not call it. Public interfaces and fields are verified against installed UE 5.8 `HierarchicalInstancedStaticMeshComponent.h:137–205,330–333`, its generated legacy macro's public access, and `SceneComponent.h:131`. Containment tolerance is 0.1 cm for cluster float bounds over the large landscape. This is CPU tree/readback evidence; it does not prove rendered visibility, actual draw calls or VR performance.

`verify_native_patch.py` applies the patch in a disposable isolated host fixture and compares both exact output hashes. Asset preparation runs no engine calls or compiler. Root must complete the corrected editor build and restart for the new UFUNCTION before invoking the rollout/placement recipes.

Correction after root's build11: the initial artifact at commit `d7cc1cd` failed C4456 because the outer mesh `FString Name` shadows an existing per-triangle `FName Name`. The retained revision renames only that outer variable and its references to `PrototypeName`; the HISM function remains unchanged. Root owns the actual corrected build12. This artifact's host patch check is not a compiler pass.
