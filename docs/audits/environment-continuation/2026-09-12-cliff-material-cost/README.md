# Conditional limestone projection sampling

CliffMaterialCost_V1 preserves the existing three limestone material variants while skipping a stochastic texture projection when its geometric weight is below0.0001. Six nonperiodic colour/normal blend nodes per parent now sample inside an explicit branch. UVs, derivatives, triangle weights, normal unpacking, surface layers, weathering, roof litter and underwater response are retained. The native Unreal normal-unpack helper is used. Geometry, collision, water, aircraft and controls are unchanged.

Four before/after views, four context views, three of51 sparse mono motion frames and four fresh-load views were inspected. No visible material cutoff/regression was found. Whole-frame differences in three cliff views averaged0.08-0.10 of255 per channel; this includes moving foliage and is supporting evidence, not an acceptance threshold. Large smooth cliff bands, protruding ledges and canopy quality remain below the reference direction.

All six paired GPU timings were lower: beach -0.1126/-0.03435/-0.0665ms; close -0.1311/-0.08755/-0.2299ms. The slower third close pair is retained. This is a modest rendering improvement, measured in mono RTX3070/D3D11 SM5/editor100%; it does not establish the headset budget. Shader instruction counts slightly increased because of branch overhead; runtime measurements motivated selection. FullAAA remains unproven.

Native compile/save and fresh15544 audit passed.529actors/1671packages, clean, zero unbuilt light/primitive interactions. Map SHA256543d197c27e6f7f5d07a6348113b494929978e033c14c0750020c0c0cf80fd91. Both editors closed cleanly. Initial inspector failed on a CustomInput Python property accessor; fixed to native get_editor_property and re-inspected before any build. Failure evidence retained.

The material save gate now explicitly permits performance-only work when visuals are reviewed as preserved, cost is verified and all three pairs in both views improve. It does not label an optimization as a visual improvement or lower the AAA requirements.

Evidence ZIP236,672,162bytes SHA25683ca0bd57aee0b122c2f49dbdc37417f75e9e5be1d4dc90a8acec0e05c657892. Every archived entry reopened and hash-verified.

This saved optimization is not yet packaged. Both playable launchers remain on verified water-shade1-1. Next: address smooth swollen bands and shelf-like ledges on the principal beach-facing cliffs, then package combined art. Physical PSVR2 testing remains user-reported complete.
