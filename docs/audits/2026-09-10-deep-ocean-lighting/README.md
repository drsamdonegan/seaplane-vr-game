# Final water policy and pre-bake checkpoint

GEN_DeepOcean now uses Movable lighting, matching the existing sea exclusion from surface lightmaps. It is a20km-wide default-lit opaque plane at-45m. Only its mobility changed; geometry, transforms, material, collision and all other actor state are unchanged. Matching beach/cliff-foot/aerial images and fresh beach/aerial views were inspected without a visible regression. This corrects lighting preparation; the water and overall AAA art remain unfinished.

Fresh11408 validates499actors/1502packages. MapSHA256: `24b9923deb0392e5cbe51e90ec6c92a16d6e1f00a2c2eb8fb74ba199d11e0a16`. The1501non-map packages are unchanged. The editor closed clean in `gates/mcp/final-prebake-clean-close-1`.

The final native inventory contains203visible static lighting receivers across166meshes, with valid separate lightmap channels and no resolution4 receiver. All declared runtime LOD mappings total459.1914Mipix. Nominal coefficient-pair full-mip storage is612.2552/1224.5104MiB for8/16-byte blocks, before actual atlas capacity and additional layers. Both sea layers are Movable; the sky dome is unlit. The five verified importance/density volumes remain. Native budget observation has no errors. Sun/Sky, exposure, fog and materials exactly match the earlier saved lighting inspection. One sun and203primitives remain unbuilt as expected before baking.

The named allocations and source/native/collision proofs in the preceding audits remain mandatory context. Streaming and final High<=6GiB/Medium<=4GiB/native90PSVR2 acceptance are not proved by this preparation. One conservatively remaining C-L1CPU bake remains; no bake or art cap was consumed here.

For bake working space, Saved/Intermediate already use D: offload junctions. Swarm still has a C: cache and14local workers; preserve its settings and use a dedicated D: cache, standalone mode and bounded local concurrency for this32GiB machine. Epic documents CacheFolder, EnableStandaloneMode and LocalJobsDefaultProcessorCount in [Unreal Swarm](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-swarm-in-unreal-engine). Restore previous settings after the owned job closes.

The attached indexed evidence archive preserves native policy/readiness/budget/light inspections, logs and image comparisons. Its paths are relative to the repository root. The next work is the actual bake and player-route lighting review, followed by current packaging and physical PSVR2 validation.
