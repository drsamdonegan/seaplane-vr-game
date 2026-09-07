# Pine branch geometry repaired in source — 7 September 2026

**The broad triangular branch artifacts are removed in the matched Blender repair view.**
Four corrected source LODs and FBXs are saved. This is a source correction with a reviewed
CPU witness, not an Unreal production rollout or AAA/VR acceptance.

## Reproduced cause

The original pine and rejected derivative were rendered through Blender MCP at the same
camera, light, physical transform/envelope, resolution and exposure. Both use the conversion's
axis scales, so the comparison is not a15m tree against a5m prototype. Their slightly different
bounds are inherent to the derivative. The original is free of the large patches; the
derivative reproduces them before any Unreal import.

Host FBX rays through three visible patches intersect opaque bark-role triangles. That
ray check uses fan triangulation and excludes alpha-tested foliage; it is not a native
draw-ID capture. A separate Blender surface query measures46 reduced bark polygons with
centroid/edge samples more than5cm from original bark, maximum34.86cm. This is a sampled
distance test, not a full Hausdorff bound. Original bark's maximum triangle area is0.003973m²;
the rejected FBX contains bark triangles as large as0.482392m².

| Original at matched size | Rejected conversion | Source repair |
|---|---|---|
| ![Original](original.png) | ![Rejected](derivative.png) | ![Repaired](repaired.png) |

All three unedited896×896 images use Cycles CPU, four threads,32samples, no denoising,
AgX/None, exposure0 and identical recorded sun/world/camera settings. Actual render times
were14.0/16.7/18.7seconds. The repaired image removes the large bark patches while retaining
the derivative's foliage. Fine leaf shading, native material differences and distant LOD
appearance remain separate work; this is one source repair witness, no new native cycle.

## Saved correction

`artifacts/environment/pine-branch-repair-v1/PineBranchRepair.blend` replaces only the
distorted bark role with whole original branches ranked by source-space size. The other
roles retain polygon-corner positions, UVs, material roles and shading normals. Materials,
texture files, twig-card geometry and the original/rejected source files are unchanged.

| LOD | Whole original bark branches | Total triangles | Bark triangles |
|---|---:|---:|---:|
|0|250|36,184|14,046|
|1|250|24,234|14,046|
|2|64|7,762|5,094|
|3|12|2,082|1,620|

No new spanning bark surfaces are generated. Retaining real branches increases triangle
cost relative to the rejected mesh, especially at distance; VR cost must be measured before
rollout. Source vertices/UVs pass readback, and corner-normal error is at most2.981e-8 per
component. The saved source was reopened and checked across all four LODs.

Standalone binary FBX checks pass triangle/material counts, identity transforms, centimetre
units, one UV channel, finite unit normals and bounds within1.34e-7m. Exported triangle
indices and every normal vector exactly match the saved Blender loop-triangle data. Maximum
exported bark triangle area is below0.004m² for all four LODs. These are serialized source
facts; Unreal render buffers, automatic LOD and stereo performance are not yet verified.

## Normal-storage correction and retained failures

Three pre-save authoring attempts stopped at the unchanged0.002 normal check. Re-encoding
the existing dead-branch normals produced twelve zero corners; automatic normals changed
those same corners. Splitting corners removed the zeros but retained errors up to0.008596.
No failed candidate was saved. All attempted helper versions and replies are retained.

Blender supports a float-vector custom-normal representation, documented in its
[4.5 release notes](https://developer.blender.org/docs/release_notes/4.5/modeling/) and
[Set Mesh Normal API](https://docs.blender.org/api/master/bpy.types.GeometryNodeSetMeshNormal.html).
The [official implementation](https://raw.githubusercontent.com/blender/blender/main/source/blender/nodes/geometry/nodes/node_geo_set_mesh_normal.cc)
identifies the `custom_normal` attribute. A disposable mesh probe in the installed5.2.1LTS
verified FLOAT_VECTOR/CORNER storage with zero readback error. The final author uses this
supported representation and removes the corner-splitting workaround. No tolerance was
widened. Explicit export triangles carry the same float normals into FBX.

The source-property supplement also records the pine trunk's `Col` vertex-colour layer and
box projection blend0.333, plus coastal colour-ramp/Mix details omitted from the first audit.
These properties have not been reproduced in native materials yet.

## Ownership and next work

Blender30808 rendered the first comparison during coordinated packaging, then closed.
Blender42924 ran the source geometry repair at BelowNormal priority, with no GPU use, and
closed/exit-verified at21:22:36Sydney. Temporary render scenes were discarded by reopening
their saved files. The separate physical-cockpit package remains the user's headset test;
this repair and the later shoreline/grass assets are not integrated into that package.

The old EF10 native pine pilot remains **parked3/3** and its production assignment remains
restored. This source correction does not silently reset that cap. Preserve it for a recorded
subsequent visual work pass; native review must address geometry import, source material
mapping/specular/translucency, all-LOD bounds and measured VR cost before forest rollout.
Independent unfinished cliff-patch integration remains available in the current environment
queue. Full AAA, combined package and performed PSVR2 journey acceptance remain open.

`evidence.zip` retains56 raw/source/request/reply/process files with hashes. The authored
manifest retains its save-time `visually_reviewed:false`; this later audit supplies the CPU
review without rewriting that producer receipt. No C++ changed or unchanged runtime suite
was rerun. The normal-storage API probe is isolated from the saved game scene.
