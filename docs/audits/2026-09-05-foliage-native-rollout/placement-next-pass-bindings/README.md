# Parked placement: Python binding correction for the next pass

Placement is PARKED after APPLY3, the third attempt this pass. This is isolated
source preparation, not a fourth attempt or a placement/visual/performance pass.
No Unreal, Blender, scene, mesh, material, or main-worktree mutation was performed.
Root owns archival and discarding the unsaved first actor. The accepted map remains
the baseline until a separately authorized next-pass execution establishes otherwise.

## Native failure and correction to the earlier review

APPLY3 in PID20668 failed before adding any instances or saving the map:
`HierarchicalInstancedStaticMeshComponent` has no `set_generate_overlap_events`.
The native builder has zero completed rows. Its trace shows count0 throughout,
the requested mesh on the current component after `set_static_mesh`, and the final
record immediately before the unavailable overlap method. The body and seed writes
returned different Python wrappers at the same component path; dynamic-shadow did
not. Those are wrapper observations, not an invented native object serial number.

The previous source review incorrectly treated a reflected `BlueprintSetter`
function as evidence of a callable Python method. The 14 earlier synthetic controls
tested reconstruction ordering and supplied that nonexistent method in their mock;
they did not test actual Python exposure. Native APPLY3 supersedes that assumption.

Immutable failed evidence in G (`C:/Users/User/Desktop/seaplane-vr-game`):

| File | SHA-256 |
| --- | --- |
| `gates/mcp/foliage-placement-apply-3/receipt.json` | `3f1bf247c77be3c85b3bfdd8d26a7acc17c18662ce7ad3e78c97dcae28c7319e` |
| `gates/foliage-placement/foliage-placement-apply-3/receipt.json` | `ec6eefc1a094d581c38d33e046826cbc3d458d2b378ed36b2958d0668e5be509` |
| Saved map before the failed operation | `39b119da5dc841857a152f7e121b3873b39318e12b90f4ca25d44488941a1ff6` |

## Actual Python generation rule

Installed engine root: `C:/Program Files/Epic Games/UE_5.8/Engine`.
`Plugins/Experimental/PythonScriptPlugin/Source/PythonScriptPlugin/Private/PyGenUtil.cpp`
lines1615–1624 requires BlueprintCallable/BlueprintEvent and excludes functions
marked ScriptNoExport, BlueprintGetter, BlueprintSetter, BlueprintInternalUseOnly,
CustomThunk, NativeBreakFunc or NativeMakeFunc. `ShouldExportFunction` at1817–1820
uses this exact predicate. C++ public access and UFUNCTION alone are insufficient.

`Source/Runtime/Engine/Classes/Components/PrimitiveComponent.h:417–428` marks
SetGenerateOverlapEvents as BlueprintSetter and the backing property as EditAnywhere
with getter/setter metadata. `PyWrapperTypeRegistry.cpp:1409–1448` separately creates
property accessors. `PyWrapperObject.cpp:852–919` supports `set_editor_property`,
resolves the property and dispatches a notifying property write. The editor readonly
mask is CPF_EditConst (`PropertyAccessUtil.h:104`), not the C++ private specifier.
Therefore the existing editor-property path is supported by source; the proposed
correction puts `generate_overlap_events=False` before every public setter and before
population, with the same immediate component reacquisition as other editor writes.
It does not call an alternate guessed function or suppress change notifications.

Every remaining proposed component mutator was checked against the export filter:

| Python method | Reflected declaration in `Source/Runtime/Engine/Classes/Components/` |
| --- | --- |
| `set_mobility` | `SceneComponent.h:1295–1296`, BlueprintCallable |
| `set_static_mesh` | `StaticMeshComponent.h:449–450`, BlueprintCallable |
| `set_collision_profile_name` | `PrimitiveComponent.h:2035–2036`, BlueprintCallable |
| `set_collision_enabled` | `PrimitiveComponent.h:2025–2026`, BlueprintCallable |
| `set_cast_shadow` | `PrimitiveComponent.h:1964–1965`, BlueprintCallable |
| `set_visibility` | `SceneComponent.h:916–919`, reflected bool overload |
| `set_hidden_in_game` | `SceneComponent.h:932–935`, reflected bool overload |
| `set_render_in_main_pass` | `PrimitiveComponent.h:2103–2104`, BlueprintCallable |
| `set_cull_distances` | `InstancedStaticMeshComponent.h:442–443`, BlueprintCallable |
| `set_material` | `PrimitiveComponent.h:1599–1600`, BlueprintCallable |
| `add_instances` | `InstancedStaticMeshComponent.h:274–275`, inherited virtual UFUNCTION |

None of these declarations carries a disqualifying metadata key or a renamed script
name. This remains source evidence, not an observed live Python inventory. The new
`hism_python_bindings` preflight reads the loaded Python HISM class and records a
callable boolean for all eleven methods plus `set_editor_property`. Any absence
fails before actor spawn. It verifies exposure only; exact arguments, effects,
instance counts, settings and native tree state still require the existing readback.
No generated project Python stubs were present in the inspected Intermediate/Saved
paths; none were generated for this task.

## Minimal candidate and controls

Only the placement producer and its independent host test change. All21 mesh proof
producers, profiles, importer, verifier, native collector, original107 collector,
assets and placements are unchanged. AddInstances stays the final mutator; all
current-component, per-row, final21, preservation, save and fresh-AUDIT guards remain.

Command from A (`C:/Users/User/Desktop/seaplane-vr-assets-mcp`):

```powershell
& 'C:/Users/User/AppData/Local/Programs/Python/Python312/python.exe' -B scripts/game/foliage_placement_reconstruction_selftest.py
```

Result: **29 host controls PASS**. The mock now deliberately lacks the excluded
setter. Four notifying property edits replace the component; all remaining setters
operate on the current component; instances are added last. Twelve missing-method
controls exercise the new class-capability inventory. Existing stale-wrapper,
lost-cull and dropped-instance failures remain. Historical cycle3 evidence is not
overwritten; new evidence is in this directory and binds current source bytes.

Before any next-pass mutation, root must run the corrected read-only PREFLIGHT on
the loaded Python runtime, bind the then-current saved scene, and review its method
inventory. Only a later bounded APPLY plus a separate fresh-process AUDIT can prove
population and persistence. No such execution is authorized by this document.

Installed source identities (SHA-256):

| File basename | SHA-256 |
| --- | --- |
| `PyGenUtil.cpp` | `252a0b06b77abd07c8dbb5972b47dc430a6d7f889eee2d5ae50a6d114b528e58` |
| `PyWrapperTypeRegistry.cpp` | `6d2a9dc9da45cbee3cf41e907ba1169812ea7a88bc5fc56e8605a17d278ff344` |
| `PyWrapperObject.cpp` | `8516139c8bdbab783e9fae1167321d85b4520bb1c0a2ac6b19f54b5458c8e619` |
| `PrimitiveComponent.h` | `814841dbc22d80d3ef9d73d87dcbbf8b1e4905bb0fd5b6a34a8c4d64509b939e` |
| `SceneComponent.h` | `a9e1cecc43547fe2dc10bae4cfdcb49d3951e89717c16c8c3e1bd0831030b1d5` |
| `StaticMeshComponent.h` | `7582e57da6a4ed56e920618bfa7dbbb6e15645e69774d3d684f9d24c97a98ddc` |
| `InstancedStaticMeshComponent.h` | `1cb4301e0373ac7cfd407652a4f3e404af514a8b3ac6c1ddac84a93ad1b57568` |
| `PropertyAccessUtil.h` | `befed031ea0150da175f82e6425b02934ca0324a94e095e2b1c02001c2e1f9d5` |
