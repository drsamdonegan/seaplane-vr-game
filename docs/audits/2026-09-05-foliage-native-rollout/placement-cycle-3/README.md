# Placement cycle3: configure the live component before adding instances

Root's APPLY2 inspection found the current first HISM with the correct pilot mesh and seed42173, but zero instances and cullEnd0. The raw observation `G/gates/foliage-placement-partial2-hism-properties.json` has SHA256 `cd38639179f4cd01955d976b30a0dde9c93b9e16d0055cd283d8aadb7f0fe51b`. The recipe had requested instances and cullEnd150000 through a component reference retained across editor-property notifications. This observation is consistent with component replacement; it does not by itself identify the exact native write that replaced the object.

Installed UE5.8 source establishes the relevant mechanism:

- Python `PyWrapperObject.cpp:852–919,1133` creates property change notifications for `set_editor_property`; its documented contract calls pre/post edit notifications.
- `ActorComponent.cpp:1432–1444,1493–1504` routes post-edit change to owner `RerunConstructionScripts` for a non-template actor.
- `ActorConstruction.cpp:581,614` destroys constructed components and executes construction again. An old Python component wrapper cannot be treated as the live instance after this path.
- `PyWrapperStruct.cpp:959–967` implements `.copy()` with an empty owner context and copy conversion. This avoids editing a BodyInstance view still attached to a component before assigning its two changed flags together.
- `PrimitiveComponent.h` exposes the public visibility/render/shadow/overlap/collision setters used here. `SetCastShadow` and `SetRenderInMainPass` update fields/render state directly; `InstancedStaticMesh.cpp:4869–4881` directly sets cull distances. These public calls are still followed by a fresh actor-component lookup.

The historical `build_island_level.py` also retained component references through deferred post-add shadow writes. Its comment prescribing that order does not establish that it is safe for the larger set of reconstruction-sensitive edits in this placement recipe; the old builder and accepted mesh proofs are unchanged.

The new placement helper performs:

1. Actor labels/tags/folder first, with no populated component retained.
2. A detached BodyInstance copy with auto-weld/simulation false, followed by a single component property assignment. Reacquire the HISM immediately.
3. Dynamic-shadow and seed editor-property writes, reacquiring after each. All configuration phases require the actual live component to remain empty.
4. Public setters for mobility, mesh, overlap/collision, shadow, visibility, main-pass, cull distances and named materials, each applied to a newly looked-up live component. Check live mesh/seed/cull before adding anything.
5. `add_instances` last, with the same world-space and navigation flags. Immediately reacquire the actor's actual current component and require the requested count. The existing full pose/settings/material/collision/native-tree guard runs immediately, then runs again for all21 actors after the full batch.

There are no component editor-property writes after instance addition. New `construction_steps` receipt records contain the stage, live actor/component paths, instance count, mesh, seed and cull values before/after each operation. Replacement is also indicated by Python-wrapper identity comparison, explicitly not a claimed native object ID. Only plain values are retained; outer failure handling preserves partial traces. No guard, source instance count, mesh proof, material identity or collision requirement is relaxed.

`foliage_placement_reconstruction_selftest.py` replaces the synthetic live HISM after every editor-property write, gives replacements the same object path, rejects all stale-wrapper access, and refuses edits to owner-backed struct views. It checks copy safety, reacquisition, ordering, AddInstances as the last mutation, and lost-cull/dropped-instance failures with retained traces. Fourteen host checks pass; this is not an engine reproduction or placement acceptance.

Root must preserve APPLY1/APPLY2, discard the unsaved failed actor by closing its owned editor, and run a fresh PREFLIGHT → APPLY → fresh AUDIT against the original saved map. The recipe does not append to or clean the failed scene. Only `place_foliage_rollout.py` and this independent test/evidence change; all21 mesh import/profile/verifier/native sources remain untouched. Actual cycle3 component reconstruction, saved18367 placement, visuals and frame cost await root's Unreal MCP execution.
