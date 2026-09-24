# Production pier lightmap repair

The four production pier meshes now use a separate, validated lightmap UV1. This removes the pier's wrapping/collapsed bake layouts while preserving its existing construction and appearance. It does **not** fix the broad dark cliff faces or constitute a lighting bake, AAA acceptance, packaged-runtime acceptance or PSVR2 approval.

The controls task explicitly released the GPU at 10:07 Sydney under the user's renewed full authorisation. Combined source `eaab7308` built successfully with UE 5.8.2. HandsDrivePhysics, FlightGuide and PromptLifecycle all passed; the single test warning was an unrelated HTTP connectivity timeout. The migrated rendered-client harness remains unrun, subject to its existing campaign caps. The current combined package is still outstanding.

## Actual scene review

Ten fresh production views were captured and inspected before editing: beach spawn, cliff-facing beach, shoreline, pier approach, pier/plane, cockpit, water toward beach, departure, exterior and aerial. Their camera manifests and original PNGs are in the evidence archive under `gates/environment-continuation/`. Five matching pier views were inspected after application; three were inspected again in a fresh editor.

The primary visible problems remain repeated cliff terraces, brick-like strata bands and projection stretching, nearly black broad recesses, noisy/plastic-looking water near the pier, overly even beach response and weak beach-to-cliff contacts. The red plane and enclosed lagoon remain the focal composition. Existing detail and forest campaigns stay parked at their recorded caps. No exposure, sun, sky, material, water, forest or aircraft adjustment was made here.

## Saved change and preservation

The source is `artifacts/environment/pier-lightmap-uv-v4/PierLightmapUV.blend`. Four new meshes are saved under `/Game/SeaplaneVR/Environment/PierLightmap_V1` and bound to existing StaticMeshActors 220, 221, 222 and 84. All nine LODs retain their exact original positions, winding, material UV0 and actual native normal/tangent/bitangent values. Independent FBX readback also verifies exact original colour, material and geometry payloads. Original material slots, component overrides, LOD distances, render-only collision settings and all other 368-actor observations are preserved.

| Mesh | Triangles by LOD | Lightmap resolutions by LOD | Lowest native density across LODs |
|---|---|---|---|
| BeachRamp | 1,040 / 12 | 256 / 128 | 22.116 texels/m |
| HingeApron | 368 / 12 | 128 / 64 | 16.708 texels/m |
| Neck | 6,584 / 12 | 512 / 256 | 8.583 texels/m |
| Understructure | 2,672 / 1,456 / 624 | 512 / 256 / 128 | 7.677 texels/m |

Source and actual rendered UV1 pass full triangle overlap, collapse, unit-square, four-pixel inter-chart padding and border checks at every effective LOD resolution. The retained border is 4.5 pixels. Component lightmap overrides are disabled, so these mesh allocations are effective. All bases are at or below 512; no allocation exception is required.

The four meshes total 774,144 allocated texels across LODs before mipmaps. A coefficient pair with complete mip chains would occupy approximately 0.984–1.969 MiB at the previously reviewed 1–2 bytes/texel pair assumptions. This excludes atlas waste, additional coefficient/shadow/AO layers and volumetric lighting. It is an allocation estimate, not measured process VRAM or whole-scene budget acceptance.

The map SHA256 is `842d16bfc47bf97bc5b4bf14acab77a49fdba661321ff284be975471a870cd7c`. Of the prior 1,311 packages, 1,310 remain byte-identical and only the map changes; four new meshes bring the total to 1,315. Save receipt `gates/mcp/pier-lm-save-1/result.json` records the complete hashes. Fresh editor 34576 reproduces every source/render payload exactly, all asset facts, all bindings and the complete saved package set, with no dirty packages. Its final lighting inventory still reports 92 unbuilt interactions, including 15 static coastal trees requiring a foliage policy. The editor closes normally through MCP after the fresh review; Blender's saved, clean background process was closed earlier.

[Evidence archive](evidence.zip) contains 334 payloads (119,835,515 uncompressed bytes), verified individually against disk and ZIP readback. Archive SHA256: `5e9720cb4951a7413a5841ef816c0dec21bf2fbe6d51fa528bd62b1898d3ba4f`. [The manifest](evidence-manifest.json) records every payload hash.

## Rejected preparation and export correction

The retained v1 smart-35 layout split small bevels into thousands of charts and produced overlaps, collapsed faces and overflow. The v2 smart-66 layout reduced unnecessary bevel charts but still failed the distant understructure. In v3, exact connected box nets repaired its 52 rectangular members. Although v3 passed overlap/padding, hinge/deck texel density remained visibly unsuitable for a useful bake allocation. V4 normalizes the valid charts by world area and packs them on deterministic pixel-space shelves. It improves density substantially and returns the understructure from provisional 1024 to 512.

These are UV preparation revisions, not new pier geometry or resets of EF6/EF8/C-L1. Rejected source and exports remain for diagnosis. C-L1 still has one remaining bake attempt; none was consumed.

Blender's normal recalculation after centimetre conversion changed the accepted thin-beam basis. Two ordinary export variants were rejected. `export_pier_lightmap_channel.py`, executed through Blender MCP, uses Blender's FBX reader/writer to retain the original geometry layers and append only the verified UV1 and its layer binding. An independent host parser verifies all original values and the new UVs; native readback then proves the rendered basis is unchanged. The successful deliverable FBXs are in `v4/export-channel/`, not the earlier export folders.

## Reproduction and next work

Use the supported Blender and Unreal MCP launch/client workflows. Discover toolsets before use and issue native calls serially. The saved v4 source can be exported with `author_pier_lightmap_uv.export()` after setting its `OUT` to v4, then processed by `export_pier_lightmap_channel.main()`. Fresh output directories are required. `verify_pier_lightmap_uv.py` accepts explicit source/output directories; the export and native verifiers retain all original-surface checks.

Unreal operations route through `environment_lighting_finish` with `PIER_LM_IMPORT`, `READ`, `APPLY`, `SAVE`, `AUDIT` and `CANDIDATE_CLOSE`; their pinned receipts deliberately prevent blind replay onto an unrelated world. Inspection/readback precede application, host verification gates binding, and assets plus map are explicitly saved.

Continue current-scene lighting readiness: remaining cliff/shore UVs and allocations, foliage/water policy, importance and volumetric-lightmap coverage, aggregate memory and the final bake prerequisites. Beach and cliff pilots remain unbound. Preserve all existing art/bake caps and the full visual/playable/PSVR2 completion criteria. The pier's material appearance is intentionally unchanged until the shared bake provides its indirect lighting.
