# Pine material source checkpoint — 7 September 2026

**The repaired pine now has better source shading, but it has not been imported into the
game.** Matched Blender views show greener needles with less silvery glare and improved
bark mapping. All four repaired geometry LODs, their original UVs and their normals are
preserved. Unreal MCP inspected the retained native pine assets and the protected world;
no native asset or scene was changed.

This advances the source preparation required by the [runbook](../../../../Seaplanes/docs/goals/GAME-RUNBOOK.md).
It does not accept forest quality, reopen the parked EF10/EF4 campaigns, or pass the AAA,
packaged journey, actual PSVR2/Sense or native 90 Hz gates.

## Reviewed source views

The before and after use identical repaired geometry, camera, daylight, world and exposure.
They are Blender Cycles CPU renders, not Unreal screenshots. Each is 896 × 896, 32 samples,
seed 120913, no denoising, AgX/None, exposure 0, gamma 1. The whole-tree camera uses an
orthographic scale of 7 m; the closer pair uses 2 m. Temporary review objects were discarded;
the saved source was reopened and its hash verified.

| Repaired geometry with earlier materials | Repaired geometry with restored source inputs |
|---|---|
| ![Earlier whole pine](before.png) | ![Updated whole pine](after.png) |
| ![Earlier branch and trunk detail](before-close.png) | ![Updated branch and trunk detail](after-close.png) |

The broad branch polygons diagnosed in the [previous repair](../2026-09-07-pine-branch-repair/README.md)
remain absent. This comparison supports a source material improvement. It does not show
native foliage shading, distant LOD selection, moving transitions or stereo cost.

## What was corrected

- Restored the four distinct source material graphs: live bark, trunk, foliage and dead
  branches. The old native candidate assigns the same bark material to both branch roles.
- Transferred the original trunk's painted `Col` blend onto each repaired LOD. Original
  trunk UVs overlap, so baking this blend into UV0 would be ambiguous. New UV1 stores the
  linear blend in U; the Blender material also receives float corner colours.
- Recovered the source object coordinates for trunk box projection after the earlier
  prototype geometry scale. Live bark retains its source UV scale; dead bark retains its
  distinct mapping.
- Restored the foliage transmission mask and source reflectivity inputs. The mask uses
  the existing 27-tile atlas layout and respects its opacity coverage. Its encoded texels
  require sRGB decoding; the separate opacity texture remains non-colour data.

The bundle is [PineMaterialSource.blend](../../../artifacts/environment/pine-material-source-v1/PineMaterialSource.blend),
with [manifest](../../../artifacts/environment/pine-material-source-v1/manifest.json),
four FBXs, four geometry/UV/normal arrays and the new 4K mask. Licensed original textures
and the existing foliage atlases remain referenced dependencies. All 19 licensed source
files and the earlier source bundles retain their hashes.

| LOD | Triangles, unchanged | Maximum source lookup distance | UV channels |
|---|---:|---:|---:|
| 0 | 36,184 | 0.002856 m | 2 |
| 1 | 24,234 | 0.006898 m | 2 |
| 2 | 7,762 | 0.016152 m | 2 |
| 3 | 2,082 | 0.052056 m | 2 |

Lookup distances describe material-factor transfer, not a new geometry clearance gate.
The original trunk colour is continuous at shared vertices; transfer uses the nearest
original triangle and barycentric interpolation. Serialized FBX readback verifies exact
triangle indices, role indices, corner normals and both UV channels against the prepared
source arrays. Position error is at most 0.00001526 cm. Saved Blender source reopened clean.

## Native preparation and limits

Unreal editor 44488 used the project's loopback MCP server, refreshed toolsets at startup,
and serial `list_toolsets`, `describe_toolset`, then `pine_material_parity INSPECT` calls.
Inspection matches all 333 protected actor observations, finds no dirty packages, and
confirms the candidate destination is empty. The old four-LOD pine has only one UV channel.
Required expression classes are available. This is a read-only inspection.

[The draft material builder](../../../scripts/game/build_pine_parity_materials.py) is
disabled by [its profile](../../../scripts/game/pine_material_parity.json). Host syntax
and source socket checks pass; native creation, HLSL compilation, import and persistence
have **not** run. No production rollout operation exists in this checkpoint's MCP wrapper.
The proposed native preparation creates a separate mask, four materials and one mesh with
four LODs in `PineMaterialParity_V1`, leaving them unassigned pending review.

The proposed reflectivity conversion follows Blender's source IOR/specular relationship
and Unreal's 0.08 specular-to-F0 convention. The leaf transmission colour is source linear
base×mask×0.8×0.5. Native two-sided foliage approximates Blender's additive translucent
closure; blending native trunk parameters/normals approximates the source two-BSDF mix.
The earlier anisotropic geometry scale remains, so original proportions and transformed
normal equivalence are not asserted.

The manifest retains its original save-time profile for provenance. The current profile
corrects the proposed box-weight normal basis: use the converted mesh local normal to
match the prepared Blender shader. Do not multiply that normal by the prototype scale.
The original position recovery still uses inverse scale and the original ground offset.

Primary implementation references: [Blender 5.2 Cycles box projection](https://github.com/blender/blender/blob/blender-v5.2-release/intern/cycles/kernel/svm/image.h),
[Blender 5.2 Principled closure](https://github.com/blender/blender/blob/blender-v5.2-release/intern/cycles/kernel/svm/closure.h),
and [Epic's local-position/normal expressions](https://dev.epicgames.com/documentation/unreal-engine/vector-material-expressions-in-unreal-engine?lang=en-US).
Installed UE 5.8 `ShadingCommon.ush` also verifies the 0.08 conversion; public expression
headers inform the draft. Source relationships alone do not establish rendered equivalence.

## Retained failures and ownership

The first source-authoring attempt stopped before output creation because Blender's library
loader replaced entries in the assigned material-name list with datablocks. Copying the
name list fixed the assertion. Source files were unchanged; in-memory material renames were
discarded on reopening. Blender's `is_dirty` flag alone does not prove scripted data was
untouched.

The first FBXs had a canonical object name but a `.001` geometry name. They and their
manifest are retained. Reserving both the authoring object and mesh names during temporary
export corrected all four FBXs; full readback then passed. The saved blend was unchanged.

Blender 37552 exited at 23:21:56 Sydney. The controls task subsequently relayed a new user
request to test the controls again. Root editor 44488 closed normally at 23:32:03, with
process absence verified before GPU handoff. The controls task reports the new game as
renderer 22420 / bootstrap 40896; preserve it during that test. No environment package rebuild
or controls checkout change was performed here.

All 1,205 native package bytes remain unchanged, including map SHA256
`d4149cb770364d6d291dfbfb1181241fe66e822c96c2dba03bab0a011d6b254d`.
The six unrelated tracked modifications also retain their earlier hashes. No C++ changed;
unchanged broad runtime tests were not repeated.

## Resume point

1. After the headset test releases the GPU, inspect current ownership and start the project
   editor through `Start-UnrealMcp.ps1 -NoHmd` with a fresh evidence directory. Discover
   toolsets, describe the builder, and inspect assets/world before a mutation.
2. Implement the bounded unassigned import operation through Unreal MCP. Inspect public
   expression pins, import the mask with the recorded encoding, compile/save each material,
   import all four LODs with two UV channels and source normals, and read back native facts.
   Inspect any partial failure before retrying; the disabled draft is not a completed step.
3. Preserve the full 333-actor baseline and package hashes, and fresh-verify the new assets.
   Compare native source-material appearance in a separate review context before recording
   a later foliage work pass. EF3/EF4/EF10 remain parked 3/3; no fourth old trial is authorized
   by this checkpoint. Broad foliage rollout still requires visible improvement, route
   preservation, moving LOD review and measured stereo cost.

[Evidence archive](evidence.zip) and [hash index](index.json) retain 72 payloads: MCP requests/results,
source inspection, failed attempts, corrected exports, matched render metadata, native
inspection/world observations, process receipts and executed helpers. Archive members use
repository-relative paths. Restore required evidence inputs to the repo before replaying
the read-only helpers; successful saved-source authoring is intentionally not rerunnable
over an existing output directory.
