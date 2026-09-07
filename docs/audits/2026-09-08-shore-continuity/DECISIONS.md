# Shore material continuity decisions

## D-SC-1 — diagnose the displayed surface before changing the water

Native inspection finds one visible water plane and no visible depth-only collision meshes. The water shader has per-pixel fog, depth absorption and no refraction. Its current graph and exposed properties are recorded without observation errors.

Hiding only GEN_Sea exposes the same jagged boundary between the detailed beach and lagoon floor. Their materials have different base textures, brightness, normals and wet roughness. An 80×80 m domain sampled every25cm finds179 shared submerged samples with matching heights to floating-point precision, and no broad overlap in those samples. This is not a continuous geometric intersection proof. The evidence points to the material boundary; the subsequent shared-material preview removes the displayed angular patches.

Restore water visibility, camera and Game View before the candidate. No diagnostic asset or map save. Preserve all1,251 package bytes throughout the control.

## D-SC-2 — correct beach/seabed integration using the existing material

Assign existing MI_CoastSand to four visible adjoining substrate components: DeepSeabed, EntranceSeabed, LagoonFloor and OuterShelf. The material samples world position, so the source mesh boundary does not define its texture/colour boundary. Reuse its existing shader, parameters and textures. Keep every vertex, mesh, collision setting, actor pose and all gameplay/water contracts unchanged.

This correction addresses integration between the later beach finish and adjacent older substrates. It does not reset or retune the closed EF1 depth-absorption campaign (3/3). The defined binding correction has a maximum of three visual cycles; cycle1 removes the close seam and retains the wider island/ocean appearance. Save it as a partial environment improvement.

## D-SC-3 — preserve limits of acceptance

Static close and wide views show the seam removal. Wider shelf scalloping, uniform water ripples, repeated cliffs and coarse forest remain. Shader statistics for the reused coast parent are1398 pixel instructions,357 vertex instructions and11 samplers; these are neither incremental GPU timing nor a stereo budget pass. No C++, Blueprint, physics or runtime input changes require an unchanged automation suite. Current combined packaging, moving stereo, full PSVR2 journey, native90Hz and AAA acceptance remain open.

Next measure the current water/substrate rendering cost and moving appearance at shore/pier views. Refresh diagnostic material scope to include the current coast-sand consumers before a native water/null comparison. Use bounded serial MCP controls with full restoration; do not repeat successful binding/persistence work. Then resume the larger cliff/canopy visual gaps with a separately evidenced solution and existing parked caps preserved.
