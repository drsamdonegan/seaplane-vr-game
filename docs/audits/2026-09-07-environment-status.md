# Environment status — updated 8 September 2026

**The environment is an improved prototype, still below the requested AAA quality.** Unreal
is the sole playable runtime; Blender supplies assets. The seven photos define the visual
style and rough lagoon/island form. Their dimensions are not acceptance measurements.

This page summarizes the saved environment after the EF3 transition rejection and restoration.
The visible scene remains the grass/shore baseline from G2f920d84; the map was reserialized.
The [pine material source checkpoint](2026-09-07-pine-material-source/README.md) now restores
missing bark-blend and foliage inputs on four repaired LODs. Matched Blender views improve
their shading. The [native checkpoint](2026-09-08-pine-material-native/README.md) now saves
six unassigned Unreal assets with four-LOD correspondence and fresh persistence verified.
Its native asset preview removes broad branch patches. The saved forest/views below remain unchanged.
The [live state](../../../Seaplanes/docs/goals/GAME-STATE.md) owns subsequent work and engine
ownership. The [runbook](../../../Seaplanes/docs/goals/GAME-RUNBOOK.md) owns execution order
and experiment caps. Earlier dated audits retain their original evidence and scope.

## What is saved

The production lagoon has clearer shallow/deep water colour, steeper terrain with matching
collision, scanned cliff sections, textured sand and pier planks, a directional daylight rig,
varied forest scale, fifteen coastal trees, fifteen shoreline rocks and581 grass clumps.
The latest fresh Unreal inspection verifies333 observed actors and the grass material/LOD
facts. The fresh restoration audit also matches all333 actor observations. There are now1211 saved
Content packages, including six unassigned prepared pine assets and four rejected cliff
candidates. All1,205 earlier package bytes are unchanged; all1,211 persist after restart.

These are partial improvements. Passing an import or persistence check does not establish
visual quality, a complete PSVR2 journey or headset performance.

![Saved pier and lagoon view](2026-09-07-groundcover/native-1/pier.png)
![Saved aerial view](2026-09-07-groundcover/native-1/aerial.png)

## Visual gaps, in order of impact

| Area | Current evidence | What a finished result needs |
|---|---|---|
| Forest and coastal foliage | Fuller aerial coverage, but close forest crowns remain large polygon lobes; coastal leaves look pale. Source repairs remove the rejected pine's large bark triangles and restore missing material inputs; matched Blender views improve. Both corrections are imported as a saved unassigned native pine; asset-editor comparison removes broad branch patches. The production forest is unchanged. | Natural branch/leaf silhouettes and convincing shading from the shore and cockpit, with stable distant coverage. Native source-material parity, reviewed rollout and VR cost remain open. |
| Limestone cliffs | Steeper walls and scanned relief help; repeated bands and abrupt scan edges dominate the pier view. Source inspection measures boundary gaps up to4.795m. A source taper failed its normal guard; the final native edge-extension trial produced dark flat strips and was restored. EF3 is parked3/3. | Irregular rock masses, believable strata and continuous joins. A later redesign must join scan relief to backing without flat skirts, preserve route clearance and improve native player views. Do not repeat the parked edge extension. |
| Water and shore | Turquoise shallows are present. The pier view still reads as a broadly uniform rippled surface with a simple sand edge. | Visible shallow seabed detail, depth variation, credible shoreline contact and readable reflections in motion. |
| Pier and aircraft | Timber texture and plank breaks are saved. The pier remains slab-like; the red aircraft exterior has simple shapes and large uniform surfaces. | Detailed supports/joins, weathering and convincing aircraft construction, finishes and cockpit presentation. |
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
