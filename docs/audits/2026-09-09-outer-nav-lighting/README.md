# Outer-cliff lighting preparation: six NavRuntime surfaces

The production map now binds 71 source-identical lighting sections for EntranceCliffs, OuterCliff_F_L/F_R/L/R/Rear_R. All116,387original triangles, winding, full render normals/tangents/bitangents, material UV0/UV1 and colours match the prior native surfaces. New UV2 layouts pass overlap, collapse, four-pixel padding and minimum4.1894texels/m at1024. UV3 is unused and prevents importer welding across lighting charts.

This measured six-mesh LOD0 exception preserves source boundaries. Three paired measurements in each view add31 beach/96 aerial draws and at most0.04865ms mono GPU time. Full candidate GPU medians are9.27-9.35ms beach and17.12-17.17ms aerial on RTX3070/D3D11SM5 editor; these are not PSVR2 acceptance. Coefficient-pair full-mip scenarios are94.67/189.34MiB for8/16-byte blocks, excluding atlas overhead, other lighting layers, VLM and runtime residency. Cache-sensitive editor memory readings do not establish baked memory use.

Explicit save and fresh-editor audit pass:480actors/1464packages, mapSHA7728b1bd1287a01fe51da1c3e678094844ca05d0e508c3be692aa4772349391a. Exactly71meshpackages were added; all1,392previous non-map packages remain unchanged, including the cockpit-fit aircraft. Every surface section is bound once and unrelated world/collision/route properties remain exact. Native audit files and paired CSVs are preserved in evidence.zip; source/proofs remain under artifacts/environment/outer-cliff-lighting-v1/nav.

Actual matched beach, cliff-foot and aerial preview views show no new gaps, material or silhouette regressions. Regular terraces, broad dark bands, flat grazing water, plain pier and repeated canopy remain below the AAA brief. This is saved lighting preparation. No bake or art-cycle reset occurred; Rear_L and flat-surface integration, one remaining C-L1 bake, current combined package and moving stereo/PSVR2 checks remain open.

Fresh beach and aerial PNGs were also opened and visually inspected after reopening. They reproduce the reviewed preparation without a new visible regression.
