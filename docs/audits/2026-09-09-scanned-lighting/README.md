# Scanned cliff lighting preparation

Three scanned-cliff receivers are saved in the production map with separate lighting UVs. All four original runtime LODs remain:882,418LOD0 triangles in total. This prepares the existing surfaces for global indirect lighting; the current scene still fails the AAA visual goal.

The first native FBX round trip changed some packed normals/tangents by one quantization step and UV0 by up to2.98e-8. That failed candidate and diagnosis are retained. The corrected serializer, dispatched through Unreal MCP, selects unit vectors inside the original signed-byte quantization cells. Native mesh-description UV restoration avoids FBX V-axis rounding. All12 independent native comparisons now preserve geometry, winding, normals, tangents, bitangents and UV0 exactly; all original colour overlays are absent and stay absent. New lighting/guard channels are exact, with no overlapping or collapsed faces and4pixel chart padding.

The named allocation exception uses8192/4096/2048/1024 per asset. Minimum native density is4.4376texels/m. The low LODs need1024 to meet the unchanged cliff gate; Unreal halves the shared allocation per LOD. Maximum coefficient atlas dimension can reach16384. The allocation review records aggregate storage scenarios and additional-layer/streaming caveats. This is preparation approval, not baked image, residency or PSVR2 acceptance.

Six240-frame samples per view (230retained) show beach GPU increases0.1142–0.149ms and aerial-0.0896–0.0594ms, with no additional draws. Per-pass GPU counters are unavailable. Both original and candidate buffers are loaded during the mono visibility comparison; neither these timings nor memory deltas prove runtime acceptance.

All3108 fixed simple/complex collision rays preserve exact hit masks, positions and normals. Nine native images—matching before/preview and fresh beach, cliff-foot and aerial views—were inspected. No new regression was found. Regular terraces, dark bands, plain pier, water and canopy weaknesses remain. Latest cockpit-fit aircraft and controls,499actors and all unrelated packages are preserved.

Saved receipt: `gates/mcp/scan-lm-scene-save-1`. Fresh22348 receipt: `gates/mcp/scan-lm-scene-fresh-audit-1`, clean499actors/1502packages. Map SHA256: `599ab3212c7530070798fd1441320c35da24fb6f8233dd3a170370a3f156366b`. Exactly three mesh packages were added and the map changed. Previous1498non-map packages are unchanged.

Source and corrected exports are in `artifacts/environment/scanned-lighting-v1`; native proof is `native-verification.json`. `evidence.zip` retains original/candidate native reads, rejected conversion, Blender requests/results, layout calculations, collision traces, CSV captures, allocation reviews and actual images. Its index pins every included path/hash. Restore those paths relative to the repository root when replaying receipt-dependent scripts; the prior flat baseline is preserved in the flat-lighting audit. No bake or parked art cycle was consumed.

Next: finish the deep-ocean lighting exclusion and final aggregate readiness, then the one conservatively remaining C-L1 bake and actual player-route lighting review. Current combined packaging and target PSVR2 motion, stereo, memory, frame-time and physical acceptance remain open.
