# Source-preserving cliff lighting partition

The production map now renders the original `SM_NAV_InteriorCliff_02_A` surface as three lighting sectors. This is saved lighting preparation, **not a baked lighting or AAA visual pass**. Repetitive cliff terraces and broad dark faces remain visible. No bake was attempted; the single remaining C-L1 attempt and all parked art caps remain unchanged.

The former whole-cliff pilot needed an unacceptable 8192 base allocation with separately authored LODs. Native automatic LOD sharing was tested and restored first. Its reduced UVs distorted small triangles below the retained 4 texels/m gate. The subsequent three-sector automatic reductions also failed that gate and were rejected, including the visible wall at 50%, 25% and 10% retention.

The saved alternative retains all 75,451 original triangles: one above-water wall (30,979 triangles) and two submerged sectors (25,638 east / 18,834 west). It introduces no generated LOD transition or moving boundary. It is a measured exception for this mesh, not authorization to remove other island LODs or subdivide the whole island blindly.

## Source and native proof

- Final source: `artifacts/environment/cliff-lighting-sectors-v2/CliffLightingSectorsComplete.blend`, SHA256 `aa4570b010c1fc8e366aa933e6423be5ce5cadfbd3cd06b15708810e4ffb3a8f`. Fresh Blender reopening verified 77 objects and exact sector geometry, UVs and MASKS colours.
- Independent FBX parsing proves that every original triangle occurs once, with exact original positions, normal/tangent/binormal data, vertex colours, material slots/indices and UV0/UV1. Only UV2 receives new charts.
- Native render comparisons before and after reduction removal prove exact original positions, winding, basis and UV0/UV1, plus exact authored UV2. Render vertex colours match the original native colours at every corresponding position.
- Full source UV overlap/padding checks pass. Each mesh uses UV2 at 1024, with minima 9.007 / 7.668 / 7.839 texels/m (above/east/west), no overlaps or collapsed faces, 4-pixel chart separation and 4.5-pixel borders. The 1024 allocation exception is recorded in `scripts/game/lighting_sector_profile.json`; halving these layouts breaks padding and two density minima. Whole-scene memory and baked allocation remain to be measured.

## Actual scene review and cost

Three held native views were inspected: cliff foot, beach/pier, aerial. The partition preserves the visible surface and contacts; the pre-bake images do not claim a lighting improvement. The first baseline had editor overlays and is retained only as raw evidence. `sectors-before-game-view` is the corrected comparison baseline. Preview and fresh images use Game View.

Each beach/aerial timing run alternates candidate/previous for six stages, with four seconds of settling and 240 captured frames per stage (230 retained). The candidate adds 3 draws at the beach and 2 aerially. Paired median GPU deltas are -0.0128 to +0.0030 ms at the beach and +0.00355 to +0.02305 ms aerially. Each test restores the exact original world, packages, camera and diagnostic settings before scene integration.

These are mono RTX3070 D3D11 SM5 editor geometry-cost measurements. Candidate totals are about 9.37 ms beach and 17.00 ms aerial; they are **not native90 or headset acceptance**. Neither these tests nor the unbaked resident-memory deltas measure the future lightmap cost.

## Saved integration

Only three new `Environment/LightingSectors_V1` assets and the production map were saved. The original render actor holds the above-water sector; two added NoCollision actors render the submerged sectors. Full world comparison preserves every original collision, physics, material, transform and unrelated actor/component property. Dedicated original cliff collision remains unchanged. A temporary first preview hit an incorrect component property name; it was restored from the unchanged saved map before correction and successful preview.

Fresh editor PID8960 verifies **375 actors / 1,318 packages**, clean, with map SHA256 `87b74f667e711b18223488e2287784ada8ecb1cbbbe07ad1563b39533510cdd3`. Fresh held views were inspected; all saved package hashes and bindings match. Editor exited cleanly at 14:26:46 Sydney. Readiness reports 79 unbuilt primitives under one light, reflecting the two added render components. No lighting-build validity is claimed.

The archive contains the raw source preparation receipts, rejected reduction readbacks, native preservation readbacks, CSV profiles, corrected comparison/fresh gallery, save/fresh world/package receipts and editor logs. `evidence-index.json` hashes every payload. Source/export assets and helpers are tracked separately.

Next: prepare the remaining visible stone/terrain lightmap layouts and scene-wide allocation before using the final bake. Current combined packaging, affected gameplay journey, moving stereo, target PSVR2 performance and the AAA environment remain unproven. Controls is separately revising the aircraft exterior; coordinate graphics ownership and integrate its reviewed result without losing the no-prompts state.
