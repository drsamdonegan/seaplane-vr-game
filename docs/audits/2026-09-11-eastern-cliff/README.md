# Integrated eastern limestone checkpoint

Source cliff-mass-v14 is selected as an intermediate improvement over the smooth, regularly terraced eastern wall. It carries scanned erosion across a complete connected face, with thinner beds and shallower relief than the rejected trials. Its curved end transitions retain the prior clean domain. The adjoining smooth cliffs, material repetition, canopy and water still prevent full AAA acceptance.

The source was authored through Blender MCP from the original CliffStructure wall and the existing CC0 CoastalCliff02. Centre-fan triangulation avoids nonmanifold edges introduced by the earlier diagonal triangulation. The225278-triangle mesh has two UV channels, zero nonmanifold edges, the same topology and all vertex heights as source12, and all1009 subdivided boundary vertices remain identical. Source14 uses horizontal scan scale1.15, vertical0.85 and55% of source12's erosion depth. The source and FBX are retained under artifacts/environment/cliff-mass-v14.

Unreal asset ContinuousCliff_V15/SM_CliffMass_01 replaces the seven Cliff01 render sectors. The original actors remain hidden for rollback. Existing colliders158 and192 now use the same exact geometry while retaining IslandTraversalQuery and IslandAircraftSafety. The render component remains NoCollision. The first binding attempt completed the mesh save and rebindings, then a preservation check caught the hidden colliders' inherited default material change. Verification now checks that those materials are solely the new mesh defaults, that the colliders remain hidden without overrides, and that all other component state matches the baseline. The failure receipt is retained.

Validation completed:

- Every native source/render triangle, winding, position, corner normal and both UV channels matches the FBX. Position error0; maximum UV error1.20e-7; packed-normal error0.00394. Fresh-editor readback is byte-identical to the initial readback.
- Both collision roles pass520 independent FBX/native ray comparisons (350hits and170misses), maximum impact error0.000970cm. Four isolated candidate route sweeps are clear. These checks do not claim a played journey.
- Five actual Unreal views inspected before selection. Source13's wider domain produced a sharp fin around-63degrees; source14 restores clean end transitions while retaining the finer erosion. Three fresh-editor views were also inspected and reproduce the selected result.
- Two rounds of three balanced GPU pairs per view were retained. The initial round includes slower samples. Repeat mono RTX3070/D3D11/SM5/100% medians: beach11.308–11.735ms, adding0.290–0.684ms; close10.555–10.633ms, adding0.550–0.857ms. These are editor timings, not headset acceptance.
- A56m native editor-camera approach produced24 sparse captures; frames000/012/023 inspected. This is not continuous video, played traversal or stereo evidence.
- Saved map e33777742bdad6b12e91921178b771472f1a580ffb1f14b19cf67168270b8589:516actors/1555packages. Fresh editor22572 verifies a clean world, all520collision comparisons, four route sweeps and zero lights/primitives with unbuilt interactions.

The compact lagoon, saved source10 central foot, V9 limestone material, ground-bounce lighting, aircraft, current controls and removed tips/grey overlay are preserved. Physical PSVR2 testing remains user-reported complete, as authorized in the brief; no new headset numbers are invented. Package replacement follows this saved checkpoint.
