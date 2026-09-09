# Inner cliff lighting partition

InteriorCliff_01 is saved as seven source-identical render sections at1024, retaining all13,499original triangles. Four above-water and three submerged groups follow existing triangle boundaries; no geometry is reshaped. Blender source/fresh, independent original-FBX-field checks and native source/render/color/layout checks pass. Native minimum area density is4.884–10.244texels/m, with no overlap/collapse and four-pixel padding. UV0/UV1 and complete original render basis are exact; UV2 carries lighting and unusedUV3 prevents near-coordinate welding.

The one-mesh LOD0 retention exception is measured, not a blanket policy. Six240-frame samples per beach/aerial view retain230frames each. Maximum paired GPU increase is0.0236ms; extra draw calls18–20. Whole aerial scene remains about17ms mono and is not PSVR2 accepted. Seven1024maps yield9.33/18.67MiB coefficient-pair full-mip scenarios for8/16byte blocks, excluding actual bake atlas waste, other lighting layers and runtime residency. See [cost review](cost-review.json).

Matching toe/beach/aerial native views show no new contact/gap/material-scale regression. [Visual review](scene-review.json) accepts lighting preparation only; original broad dark bands, terrace repetition and flat grazing water remain below the reference direction.

Only seven new mesh packages and the production map changed. Every earlier non-map package and all collision components remain exact. Save/fresh audits pass381actors/1353packages clean; mapSHA2c7940aeac909e99d711f19e66fbde7702aa5877596f6dd47b377c1cb9652ac2. Receipts `gates/mcp/cliff01-lm-scene-{save,fresh-audit}-1`; gallery `gates/lightmap-allocation/cliff01-fresh-views`. No bake was attempted; one C-L1 remains. Current packaged runtime/stereo/AAA acceptance remains open.

The first FBX export failed before writing files because encoded FBX properties were treated as parsed values. Corrected export uses encoded setters and independently passes all original fields. Blender MCP's suggested quit API is unavailable; the verified owned background process was stopped only after the fresh clean source check.
