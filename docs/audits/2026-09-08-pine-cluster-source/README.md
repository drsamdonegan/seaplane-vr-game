# Distant pine source candidate — 8 September 2026

**A provisional Blender source candidate is ready for Unreal preparation. It is not imported or visually accepted in Unreal.** The saved 64-tree trial stays partial at 2/3; the production map and all 1,215 Content packages are byte-identical. The goal remains below AAA quality.

The previous [native diagnosis](../2026-09-08-pine-motion/README.md) found thin crowns and a 1.72–1.80 ms GPU contribution from the 64-tree group at its 80 m editor control. This source work tests a different representation for the distant foliage, retaining the two close LODs exactly. Triangle reduction alone does not demonstrate a GPU saving.

## Source result

Blender MCP process 42984 grouped all 6,665 original needle quads and baked unlit base colour, encoded object-space normals and a transmission/roughness mask into three orthogonal views per spatial group. No sunlight or native green tint is baked into the atlases. Version 1 used 18 groups and was rejected because enlarged/aerial views showed large floating sheets and dark blocks. Version 2 uses 80 smaller groups (240 crossed planes, 480 foliage triangles) in three 4,096-pixel RGBA atlases. It reduces those large artifacts and retains a fuller distant silhouette; flattened layers remain visible when enlarged. It is intended for distant LODs only.

| LOD | Saved trial triangles | Candidate triangles | Geometry |
|---|---:|---:|---|
| 0 | 36,184 | 36,184 | Original repaired close geometry, exact arrays |
| 1 | 24,234 | 24,234 | Original repaired close geometry, exact arrays |
| 2 | 7,762 | 2,352 | 1,872 whole wood triangles + 480 foliage triangles |
| 3 | 2,082 | 1,262 | 782 whole wood triangles + 480 foliage triangles |

![Final candidate at distant source view](candidate-v2-distant.png)
![Final candidate LOD3 enlarged source view](candidate-v2-lod3-front.png)

These are matched Blender CPU renders, not Unreal screenshots or a native shading/performance gate. The comparison uses the saved native green tint, alpha clip 0.33, AgX, a fixed sun/sky and 32 CPU samples. It does not reproduce Unreal opacity-preserving mips or its complete foliage shading. The aerial candidate image in this audit predates a Blender-only trunk colour-attribute correction; final distant/LOD3 views match the exported blend hash.

## Verified and retained

- Final blend SHA256: `33ff4359129c5dbc687efa7054ef057055070da32477825ba07dc1861f14ca18`.
- Four serialized FBXs match source triangle indices, corner normals, material roles and both UV channels exactly; position error is below 0.00005 cm. Five material slots survive export. Native import has not been tested.
- Near geometry, UVs, normals and trunk data remain exact. Far wood keeps whole source branches and UV/normal data. The missing Blender `Col` attribute was reconstructed from existing UV1 without changing geometry or native trunk values.
- Projected quad corners stay within their source cluster bounds. This is a source bound check, not transformed world route clearance or flight acceptance.
- All three atlases have identical alpha. Eight-pixel RGB dilation leaves alpha unchanged. Base is sRGB; normal and packed channels are linear. RGB normal values decode as `normalize(rgb * 2 - 1)` and need the correct instance normal transform in Unreal, including its coordinate convention and nonuniform scale.
- Source visual reviews used 2/3. The rejected 18-cluster bound (<2,200 LOD2 triangles) remains recorded; V2 deliberately increases the budget to 2,352 for smaller groups. This is a source design tradeoff, not a passed performance gate.
- Original repaired source, all 1,215 native packages and six unrelated files remain byte-identical. Source helper mutations are disabled after this checkpoint.

The initial preparation failed on NumPy integer JSON serialization after creating temporary groups; that unsaved work was inspected and preserved before reopening the unchanged source. A preliminary inspection request contained an ineffective conditional assertion; its observed hash is evidence only. Subsequent preparation, bake, assembly and export pins perform actual checks. Both failures and every successful request/receipt are retained.

Blender reopened the exported file cleanly. The MCP quit operator was denied; its suggested `bpy.app.quit` API was absent. The exact owned background process was then stopped from the host after checking its identity and clean saved receipt, at 03:55:19 Sydney. This was not a normal engine shutdown. All root engines are closed.

## Next native work

Prepare a separate, unassigned candidate through serial Unreal MCP. Inspect before changing anything. Preserve the old four materials for the close LODs and add a fifth clustered-foliage material. Explicitly verify object-space normal decoding/instance transform, linear RGB storage (not tangent-space normal compression), alpha filtering, section mapping, UVs and manual LOD thresholds. The old four-role import/trial guard does not cover this asset.

Only after preparation passes may this candidate replace the existing 64-tree HISM in the remaining **third** visual cycle. Preserve roots, quaternions, original heights and dock/departure bounds. Review near/far and moving native views; measure the changed group's GPU contribution against the saved control. If it does not improve appearance and cost, restore the saved partial and advance independent shore/pier/aircraft work. EF3/EF4/EF10 remain parked 3/3. Do not repeat unchanged successful source/export checks. Native stereo, 90 Hz, whole-island rollout, current package and actual PSVR2 journey remain open.

`index.json` hashes 1,038 exact raw/source payloads in `evidence.zip`, including rejected V1, all 882 bake tiles, 14 review images/receipts, final export checks and process evidence. Canonical V1/V2 source assets are under `artifacts/environment/pine-cluster-source-v1` and `pine-cluster-source-v2`.
