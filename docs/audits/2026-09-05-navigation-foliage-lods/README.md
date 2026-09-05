# Retained foliage LOD source candidate

Cycle 2 is retained for later Unreal MCP integration. It adds three lower LODs for **exactly the 21 prototypes** used by the frozen navigation placement. The original LOD0 mesh signatures and all 18,367 placement transforms remain unchanged. The original source files and native mesh packages were not edited. No billboard or native LOD/cull behavior is accepted here.

[runtime-profile.json](runtime-profile.json) binds the existing prototype packages, source and serialized arrays, 63 lower-LOD FBXs, named leaf/bark material roles, all-LOD bounds and evidence. [RetainedFoliage_LODs.blend](cycle-2/RetainedFoliage_LODs.blend) was saved/reopened before export. The export helper uses temporary scenes and reloads that unchanged source afterward.

| Uniform LOD across all placements | Triangle-instances | Per-prototype range |
|---|---:|---:|
| Original LOD0 | 98,803,764 | Existing retained geometry |
| LOD1 | 40,647,119 | 1,182–2,514 |
| LOD2 | 26,213,522 | 752–1,650 |
| LOD3 | 5,645,172 | 210–338 |

These are source geometry sums, **not frame time, draw calls or a measured visibility workload**. The far geometry sum is 94.3% below the original worst case; actual savings depend on the camera, switching thresholds, occlusion, shadows and culling. A performant VR forest is still unproved.

## What changed and what was inspected

LOD1 keeps the first leaf-only collapse at 40%; bark and branches are copied exactly. The first cycle's stronger 12%/4% collapses visibly thinned the crowns into isolated triangular scraps. Their evidence stays under `cycle-1`, but those LOD2/3 meshes were not exported for integration.

Cycle 2 uses each source crown clump's actual support vertices for LOD2, with reduced leaf-spray outlines. LOD3 groups source crown components into 10 volumes (6 for small trees), using support hulls contained within the original tree bounds. It fills some internal gaps; it does not enlarge the prototype or create leaf billboards. LOD1 is unchanged from the first cycle and can extend slightly beyond its original AABB because of collapse placement: the maximum measured outward extent is **0.0545015 m**. The profile supplies the union bounds and requires native readback to encompass every LOD. Scale remains 1.

Both [front](cycle-2/grid-0.png) and [45-degree](cycle-2/grid-45.png) CPU grids were inspected. LOD1/2 retain the overall crown/clump arrangement. LOD3 is visibly blocky at this enlarged inspection size and is suitable only as a candidate for distant switching. It is not a close-up art substitute. No third geometry cycle was taken. The grids use common mean green and bark recipe values to remove random color bias; they are not native Unreal material renders.

Independent opaque coverage measurements cover every prototype at 12 directions, with 192px and 16px rasters. At 192px, mean silhouette IoU is 0.938 / 0.943 / 0.855 for LOD1/2/3. At 16px, LOD3 mean is 0.943 and minimum 0.880. These metrics measure binary projected coverage; they cannot prove stereo quality, native shading or invisible LOD transitions.

## Persisted export checks

The host verifier parsed all 63 actual binary FBXs and checked canonical Model/Geometry identity, identity transforms, centimetre metadata, exact saved triangle/material arrays, finite unit corner normals and absence of added UV/color/collision channels. Maximum vertex serialization error is **0.00003052 cm**. Eight corrupt controls reject wrong units, name, axis, vertex, winding, material, zero normal and extra UV.

The exporter writes source-local vertices in centimetres with X forward, Y left and Z up. Blender's FBX header uses UpAxis2/+1, FrontAxis0/−1, CoordAxis1/−1, and a float32-derived UnitScaleFactor of 0.9999999776. The initial host check incorrectly demanded exact1 and positive header signs; the corrected check binds the measured exporter convention and rejects the opposite sign. Raw vertex correspondence remains independently verified. Unreal import must reflect Y exactly once, with no extra 100× scale or translation. Native import is still pending.

`cycle-2/serialized/*.npz` contains the **actual FBX** vertex, triangle, material and corner-normal arrays for native readback. Do not compare imported normals only against authored Blender arrays after centimetre conversion. Materials stay mapped by the original source slot names to the existing `MI_Leaves_Mid` and `MI_Bark_Island`; unused roles may be pruned by the importer. The source has no UV channels and uses the existing procedural foliage material pipeline.

## Integration limits

Use a reviewed native derivative preserving the original LOD0 data and package provenance. Add only the delivered LOD1/2/3 files; no LOD0 FBX is delivered. Keep foliage `NoCollision`, verify every imported LOD and its section mapping, and verify native bounds contain the supplied union.

Start the LOD3 visual review at no more than about 1% projected screen size. Its enlarged studio shape is not accepted close up. Choose LOD1/2 thresholds and distant fade/cull in the actual level, then inspect motion and stereo transitions and measure PSVR2 frame time. No screen threshold, cull distance, billboard or performance result is promoted by this source candidate.

`mcp/` contains serial official Blender Lab MCP requests and responses. One initial empty-scene operator was rejected because it reset preferences; the tool's permitted `read_homefile(use_empty=True, use_factory_startup=True)` alternative was used. No sandbox bypass occurred. The cycle2 first guard also stopped on previously preserved LOD1 extent drift; that drift is now explicitly measured rather than incorrectly described as bounded by LOD0. The original guard source is retained as `author_volume_lods_initial.py`.

`artifact-bindings.json` pins the complete payload. Source authoring, save/reopen, two visual cycles and persisted verification are complete; Unreal integration, culling and headset acceptance remain separate work.
