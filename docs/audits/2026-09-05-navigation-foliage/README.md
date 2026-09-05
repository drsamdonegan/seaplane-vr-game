# Navigable island foliage placement — retained source candidate

One deterministic placement candidate was authored through the official Blender Lab MCP, saved and reopened. It contains **18,367 trees at scale 1**, using 21 existing prototype identities. This is a source candidate for the new navigable terrain, not an imported or VR-accepted forest. No Unreal assets or main checkout files were modified.

The saved source is [Island_Navigable_Foliage.blend](Island_Navigable_Foliage.blend). [runtime-profile.json](runtime-profile.json) is the import handoff; [placement-verification.json](placement-verification.json) records the independent saved-source checks. The original navigation, boarding, cockpit and parked pine files remain separate and unchanged.

| Item | Measured value |
|---|---:|
| Source instance count | 18,367 |
| Used prototypes / available prototypes | 21 / 24 |
| Broadleaf A / B / rim / small tree | 7,788 / 6,685 / 2,630 / 1,264 |
| Source scale for every instance | 1, 1, 1 |
| Eligible projected terrain area | 641,922.907 m² |
| Minimum saved trunk spacing | 3.399973 m |
| Maximum saved position rounding | 0.00003052 m |
| Worst-case LOD0 triangle-instances | 98,803,764 |
| Used source material sections across 21 batches | 63 |

The 63 sections are an inventory count, **not measured draw calls**. These retained prototypes have a costly single LOD. Runtime LOD/cull authoring and headset frame-time measurement are required before VR acceptance. No enlarged tree meshes or unaccepted pine prototypes were used.

## Placement and clearance

`author_scatter.py` samples area-weighted triangles from Plateau L/R/Rear and RearRidge using a SHA256-indexed sequence. A continuous cluster/clearing field varies density; minimum trunk spacing suppresses local crowding. Trees retain source physical dimensions and rotate only around source +Z. Height must be at least 15 m, slope at most 25 degrees, and the moss mask must meet the configured threshold. A highest-surface query over all 614,754 terrain triangles rejects placement on hidden lower surfaces.

The independent host verifier uses its own triangle bins and vertical intersection implementation, rather than Blender's authoring BVH. It checked **91,835 root-support points**, with maximum ground-height error 0.00001197 m and maximum five-point support height span 0.273602 m. It also verifies source triangle/barycentric bindings, saved transforms, exact prototype arrays, CSV identities and the source-to-Unreal coordinate reflection. Occupied lane, berth and shore-route negative controls are rejected.

Conservative full-tree XY bounds exclude the 900 × 30 m takeoff lane, dock/supports, the entire gangway rotation envelope, the aircraft berth plus 10 m straight departure, and the shore route. Measured minimum separation beyond those reserved bounds is 57.624 m for the lane, 60.476 m for the gangway envelope, 53.729 m for berth/departure and at least 26.455 m for the shore route. These are source placement checks; they do not establish live aircraft movement, collision behavior or continuous root/ground contact.

The 188 original navigation objects retain their recorded vertex/triangle arrays, transforms, parents and material names in the new derivative. This snapshot does not claim full UV/normal equivalence inside the derivative; the original frozen navigation `.blend` byte hash is independently unchanged.

## Exact import seam

Each `batches/<prototype>.csv` contains stable instance ID, source XYZ metres, source quaternion XYZW, and scale. The profile binds each CSV, existing Unreal mesh package and named material role. `persisted-instances.json` adds the source terrain sector, triangle index, barycentric sample and saved source/Unreal transforms for every row.

Convert a position exactly once: **(100x, -100y, 100z) cm**. Convert source rotation XYZW to **(-qx, qy, -qz, qw)**. Existing Unreal prototype meshes already have their physical centimetre dimensions. Do not apply another source FBX scale or reuse old-landform HISM positions.

Used prototypes are `SM_Veg_broadleaf_a_00..05`, `SM_Veg_broadleaf_b_00..05`, `SM_Veg_broadleaf_rim_00..05`, and `SM_Veg_small_tree_00..02` under `/Game/Generated/Island/Foliage/`. Bind `MAT_Bark` to `MI_Bark_Island`; all three named `MAT_Leaf_Broadleaf*` roles bind to `MI_Leaves_Mid`. Resolve names, not slot indices. Interchange can prune unused source slots. Runtime collision is intended to remain `NoCollision` for these batches.

## Composition review

The three-image cap includes the first invalid preview. [aerial.png](reviews/aerial.png) used FBX default white materials and captured appended aircraft transforms before its parent hierarchy was evaluated; it is **invalid for green coverage and aircraft scale review**. Its script, scene and receipt are retained as rejected evidence. The failed corrected preflight then exposed an incorrect expected render height: the measured render-only source height is 2.97 m, not the taller helper/collision envelope. No render was produced by that failed preflight.

[aerial-corrected.png](reviews/aerial-corrected.png) uses the retained authored green leaf/bark recipe as a labeled Blender approximation. All 27 aircraft render-part vertex arrays match the frozen boarding source exactly before berth placement; the reference dimensions are 10.5 × 8.25 × 2.97 m. The aerial shows irregular green coverage and a clear lagoon/departure corridor. Pale gaps remain conspicuous between crowns and the retained crowns still look coarse; this does not match the references' lush continuous canopy.

The final [lagoon view](reviews/lagoon.png) was inspected: a varied green tree line follows the upper ridge, with isolated crowns on eligible upper terraces; the dock/aircraft remain clear. The lower cliff and shore are bare as intended by the placement exclusions, but the broad pale terraces and thin distant crown line still lack the reference's layered vegetation richness. All views use the fixed source cameras, one sun, Cycles CPU, 4 threads and 12 samples. The flat water, simple terrain shading and leaf-noise approximation are not the Unreal materials, so these images do not establish native material or AAA quality acceptance. No further placement iteration was taken.

## Source identities and reproducibility

- Saved foliage blend: `9b33bc0b83a61b5175c6877dbc5e07290c837d75446ef65377de7ae6446dfafc`.
- Runtime profile: `04af09063cc57c1de7de95e0381dd1d598ad003a919c9ae85eead6797ba943e1`.
- Frozen navigation blend: `2aabed0fb74245bd38cca73bbb3821cd17098b7b9e6f2938d9d299b79124de56`.
- Retained source foliage FBX: `c375180e56a1e935f7ef82ee5e4e4e3de07b202aa5bd1773ff4748707ecc06a9`.

`mcp/` preserves serial inspect/import/generate/populate/save/reopen/preview requests and responses. `artifact-bindings.json` pins the final payloads. Builders refuse overwriting earlier outputs. Regeneration needs a new output folder/profile and official Blender MCP; the host verifier does not author geometry. The next authorized pass is a separate exact-prototype LOD derivative, preserving these placement and LOD0 source identities.
