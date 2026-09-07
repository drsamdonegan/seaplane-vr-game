# Environment status — updated 8 September 2026

**The environment is an improved prototype, still below the requested AAA quality.** Unreal
is the sole playable runtime; Blender supplies assets. The seven photos define the visual
style and rough lagoon/island form. Their dimensions are not acceptance measurements.

This page summarizes the saved environment after the [pier structure pass](2026-09-08-pier-structure/README.md). The pier now has substantial posts, cross-beams, longitudinal beams, braces and fasteners, saved in EF6 cycle2/3 and verified after reopening.335actors and1,221Content packages are current.64rim trees retain the earlier fine branches/green tint; the final distant-canopy candidate was rejected and restored. The [live state](../../../Seaplanes/docs/goals/GAME-STATE.md) owns the queue/ownership and the [runbook](../../../Seaplanes/docs/goals/GAME-RUNBOOK.md) owns order/caps. Earlier dated audits retain their original scope.

The [forest distance and cost audit](2026-09-08-pine-motion/README.md) now adds46native camera samples and visibility controls. At the80m editor view, the64-tree group adds1.72–1.80ms GPU time while still showing sparse crowns. Expansion is deferred until canopy coverage and distant rendering improve. All334actors and1215package bytes remain unchanged; this diagnostic consumes no visual change cycle.

The [final distant-canopy trial](2026-09-08-pine-forest-final/README.md) is rejected and parked at three of three cycles. Its lower GPU cost came with detached dark foliage patches in the far view. The earlier64 fine-branch pines and green tint are restored, explicitly saved and fresh-verified. All1,219non-map packages remain unchanged; the restored map is reserialized, total1,220packages. The five candidate assets remain unassigned. The subsequent pier structure pass is saved after cycle2/3; next is aircraft exterior inspection.

## What is saved

The production lagoon has clearer shallow/deep water colour, steeper terrain with matching collision, scanned cliff sections, textured sand and pier planks, a directional daylight rig, varied forest scale, fifteen coastal trees, fifteen shoreline rocks and581 grass clumps.64 repaired pines now replace existing rim trees while preserving their roots, rotations and heights. Fresh Unreal observation now verifies335saved actors, including the added pier understructure. The forest trial saved1215Content packages. Subsequent distant-canopy preparation adds five unassigned candidates, bringing the current total to1220. The rejected final trial restores the saved forest; the subsequent pier pass adds one native mesh and one actor, total1221packages. All1219previous non-map bytes remain unchanged.

These are partial improvements. Passing an import or persistence check does not establish
visual quality, a complete PSVR2 journey or headset performance.

![Saved pier structure and lagoon view](2026-09-08-pier-structure/shore-side.png)
![Saved aerial view](2026-09-08-pine-forest-trial/aerial.png)

## Visual gaps, in order of impact

| Area | Current evidence | What a finished result needs |
|---|---|---|
| Forest and coastal foliage |64 saved rim pines have finer branches and a greener tint. Most forest crowns remain polygon lobes; coastal leaves are pale. Sparse pine crowns and the boundary to coarse trees remain visible. | Convincing varied forest forms and continuous near/far coverage, supported by moving LOD/stereo cost before broad replacement. |
| Limestone cliffs | Steeper walls and scanned relief help; repeated bands and abrupt scan edges dominate the pier view. Source inspection measures boundary gaps up to4.795m. A source taper failed its normal guard; the final native edge-extension trial produced dark flat strips and was restored. EF3 is parked3/3. | Irregular rock masses, believable strata and continuous joins. A later redesign must join scan relief to backing without flat skirts, preserve route clearance and improve native player views. Do not repeat the parked edge extension. |
| Water and shore | Turquoise shallows are present. The pier view still reads as a broadly uniform rippled surface with a simple sand edge. | Visible shallow seabed detail, depth variation, credible shoreline contact and readable reflections in motion. |
| Pier and aircraft | Timber planks, substantial posts, beams and braces are saved. The straight deck is still uniform; the red aircraft exterior has simple shapes and large uniform surfaces. | Further weathering and convincing aircraft construction, finishes and cockpit presentation. Aircraft source inspection is next. |
| Ground dressing | Scanned rocks and fine grass improve nearby shore detail. Grass becomes difficult to see around20m; the wider beach remains sparse. | Purposeful clusters, natural ground transitions and controlled distance behaviour. Diagnose alpha/LOD contribution before increasing grass density. |
| Composition | The aerial view has a lagoon, forest and ocean outlet. It is broader and more open than the intimate reference cove. | Preserve the sheltered lagoon character and a safe takeoff route. Shape and dimensions may change when supported by visual and flight review. |

## Acceptance still open

Review a continuous shore-to-pier-to-cockpit route and the island during flight, then test
moving stereo appearance and native90Hz performance on the actual PSVR2. Static editor
captures do not supply those results. The controls task is working in a separate checkout;
its package must receive the latest environment before combined game acceptance.

Current focused evidence: [saved grass and fresh audit](2026-09-07-groundcover/README.md),
[shore rocks](2026-09-07-shore-rocks/README.md),
[source conversion diagnosis](2026-09-07-canopy-parity/README.md),
[source branch repair](2026-09-07-pine-branch-repair/README.md),
[source material restoration](2026-09-07-pine-material-source/README.md),
[native pine preparation and comparison](2026-09-08-pine-material-native/README.md),
[cliff join diagnosis](2026-09-07-cliff-integration/README.md),
[rejected transition and restored scene](2026-09-07-cliff-transition/README.md),
[rejected pine and restored canopy](2026-09-07-pine-derivative/README.md).
