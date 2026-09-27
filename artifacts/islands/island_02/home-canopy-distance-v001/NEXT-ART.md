# Next: home shore planting

Use fresh native beach and lagoon views before changing placements. The saved-world read-only inventory in `next-planting-inventory.json` identifies a concrete palette mismatch worth inspecting:

- `Island02_BeachGrass_A` through `_E` use the compact island's `Island02/BeachTufts_V2Trial/SM_BeachTuft02_*` meshes.
- `HomeArt_Dressing_grass_A` through `_E` still use `Environment/Groundcover_V1/SM_ShoreGrass_*`.
- Home beach pebbles already reuse `Island02/BeachLimestone_V2Trial`, while compact beach talus uses `Environment/ShoreRockLightmaps_V1` ledges and boulders.

Inspect the grass geometry, material bindings, root bounds, instance transforms and actual appearance. Try one small home patch using the accepted compact-island tuft variants, adapting root scale and placement to the home shore. Review at beach height and across the lagoon before expanding. Use irregular pockets in dry sand and rock bases, with open beach and believable wet shoreline. Do not infer that an asset is unapproved from its historical `Trial` path.

This is a next-step lead from saved scene data, not a claim that current home grass is defective or that a swap has been performed. Preserve the newly delivered woodland and the compact island's scenery. No flight or pilot tests.
