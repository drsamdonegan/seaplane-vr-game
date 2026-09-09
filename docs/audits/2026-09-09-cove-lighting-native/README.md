# Cove lighting integrated in production

The five cave/inner-cove surfaces now use29 verified lighting sections in the saved production map. All122,051 original triangles, winding, normal/tangent/binormal fields, material UV0/UV1 and vertex colours are exact in Unreal render data. The added UV2 layouts pass overlap, collapse, unit bounds, four-pixel padding and minimum4texels/m at1024 (actual minimum4.115). UV3 is an unused weld guard.

The bounded LOD0 allocation preserves section boundaries and passes paired geometry-cost review: largest increase0.0594ms,47–71extra draws across six240-frame samples per beach/aerial view. This is a mono D3D11 SM5 RTX3070 editor comparison. Whole-scene aerial medians16.96–17.05ms do not establish PSVR2 feasibility. Coefficient-pair full-mip memory scenarios38.67/77.33MiB exclude atlas overhead, other lighting layers, VLM and actual residency.

Held beach, cliff-foot and aerial comparisons show no new visible surface/contact/silhouette regression. This is integrated lighting preparation, not a visible solution to the broad dark bands. Regular terraces, repetitive cliff material, flat grazing water, plain pier and canopy repetition remain below the references. All seven references were reopened during this review.

Save and fresh-editor checks pass:405actors/1382packages; mapSHA4eca79357681eda621b02707744ee236d776ff90178b004369019c6730928e56. Exactly29packages were added; all1353 earlier packages except the map remain unchanged, including the latest straight-nose aircraft. Fresh editor20024 verified all29 mesh metadata records, captured matching views and closed cleanly. Final receipt is `gates/mcp/cove-lm-v2-scene-fresh-close-1`.

[Native proof](native-verification.json), [cost review](cost-review.json), [visual review](scene-review.json), [raw evidence archive](evidence.zip) and [hash index](evidence-index.json) retain the review. Earlier lost unsaved imports remain in the source-checkpoint audit. No bake was attempted. One C-L1 remains, all parked art caps remain, and fullAAA/current final package/moving stereo/PSVR2 acceptance remain unproven.
