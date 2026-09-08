# Environment status — updated 8 September 2026

Current cliff work: [projection diagnosis and prepared native inspection](2026-09-08-cliff-projection/README.md). No new cliff preview or saved art change; the controls task owns the GPU for its replacement headset test. Beach/cliffs remain the priority and grove detail is deferred.

**Current visual priority — 2026-09-08:** The user expects little time among the trees. Keep the grove reasonable as background and direct art work to AAA beach and lagoon cliffs, judged from walking, pier and aircraft views. Further forest planting and close-grove/fade work are deferred; performance and the full Unreal/PSVR2 goal remain open.

**Beach gravel transitions saved — 2026-09-08:** [audit](2026-09-08-beach-detail/README.md). Blender MCP reviews a measured 3 m coastal gravel source; Unreal MCP blends it around fifteen existing shore rocks. One beach material binding and five new assets are saved, source/native cycle 1/3. Five matched views improve close ground detail; three fresh views confirm persistence. Fresh editor 44988 verifies 344 actors, 1,295 package hashes, clean assets and all foliage policies. All 1,289 previous non-map packages and six unrelated edits remain unchanged. Added base-pass cost is 0.159–0.161 ms with no extra draw calls; this is a desktop measurement, not headset acceptance. The wider beach, cliff repetition/joins, water and aircraft still need substantial work. Next: inspect the main cliff material projection and source scale; both rock colour channels currently use the same generated limestone image, and both normal channels use the same normal. Use that evidence to define a backing-material correction, preserving routes and existing geometry while retaining all parked cladding/scan/heightfield caps. Do not repeat the completed beach comparisons or return to forest detailing.


**Low shrubs and ferns saved — 2026-09-08:** [audit](2026-09-08-understory/README.md). Blender MCP prepares four shrub and four fern variants; Unreal MCP saves 24 shrubs and 56 ferns in eight groups across five patches. Source cycle 1/3, native cycle 1/3. Six matched views show improved close vegetation; two obstructed distant grove views are excluded. All 16 native mesh levels pass position/topology/UV/normal correspondence, both materials compile, and fresh editor 41964 verifies 344 actors and 1,290 packages clean. All 1,270 previous non-map packages, routes, tree/grass policies and six unrelated edits remain intact. Map SHA256: `493c1bd078e49e2cb244efc5d85371bdac55561f3193d1d8c5b36b38135764dc`. Twelve 240-frame visibility controls measure added grove GPU cost of 0.015/0.144/0.204 ms; shore +0.008/+0.226/-0.112 ms. Whole-scene GPU time is 18.803–18.863 ms in the grove and 8.326–8.610 ms at the shore on RTX 3070/D3D11 SM5/mono; native 90 Hz and stereo remain open. Original sources remain intact; both editors exit normally, last 09/08/26 14:26:20 Sydney. 233 payloads totaling 142,841,918 bytes are archived and hash-verified. Whole environment remains below AAA: broader forest, limestone, ground transitions, water motion and aircraft/cockpit still need work. Current combined package and full PSVR2 journey remain open. Next: improve the rock-to-sand ground transitions around the three shrub patches with a bounded native material/contact study. Inspect current surface bindings and root/contact views first; preserve existing plants, terrain, collision and walking/boarding routes. Then review moving plant readability and fade before wider planting. Keep understory source/native cycles at 1/3, floor cycles at 2/3 and all prior canopy/cliff caps; do not repeat passing import, timing or fresh checks unchanged.


Latest: [forest floor and root contacts](2026-09-08-forest-floor/README.md) save physical-scale leaf litter on four terrain meshes and blend the existing64-crown root skirts. Source2/3/native2/3; fresh persistence passes for336actors/1271packages. Close-grove added material cost is0.14–0.30ms in monoscopic editor measurements. Three fresh views are reviewed separately. Coarse canopy/cliffs and full AAA/stereo/native90 acceptance remain open. The earlier distant canopy trial remains rejected at3/3; its caps are unchanged.

**The environment is an improved prototype, still below the requested AAA quality.** Unreal
is the sole playable runtime; Blender supplies assets. The seven photos define the visual
style and rough lagoon/island form. Their dimensions are not acceptance measurements.

The [saved grove LOD policy](2026-09-08-crown-distance/README.md) now reduces the64-tree80m contribution to1.49–1.58ms while retaining reviewed close detail and distant silhouette. Source1/3/native2/3,336actors/1265packages, all1264non-map bytes preserved; fresh native policy persistence passes. A substantially cheaper far representation is still needed before broader forest replacement. Earlier first-cycle costs below retain their historical scope.

Latest saved checkpoint: the [coastal broadleaf grove](2026-09-08-broadleaf-forest/README.md) replaces64 coarse original trees with detailed branching trunks and individual leaves. Native cycle1/3 is saved and fresh-verified:336actors/1265packages, all1250previous non-map packages preserved. The64 saved corrected pines remain. This improves close detail, but the new grove adds6.32–6.37ms at the held80m desktop view (whole scene20.61–20.64ms), so wider rollout is deferred for a cheaper distant representation. Pale/noisy distant foliage, repeated forms and poor ground integration remain. Source/import/fresh checks pass; stereo/native90 and AAA acceptance do not.

Earlier checkpoints follow in their original scope.

This page summarizes the saved environment after [pier structure](2026-09-08-pier-structure/README.md) and [aircraft painted finish](2026-09-08-aircraft-exterior/README.md). The pier has substantial posts, beams, braces and fasteners. Nine red aircraft parts now have shared 4K paint, panel seams and restrained fastener/roughness detail. Both are saved partial improvements, verified after reopening. 335 actors and 1,251 Content packages are current after the [fittings pass](2026-09-08-aircraft-fittings/README.md). The later [shore continuity correction](2026-09-08-shore-continuity/README.md) removes the angular lagoon colour border through four shared sand bindings, with no new assets. 64 rim trees retain fine branches/green tint; the final distant-canopy candidate was rejected and restored. The [live state](../../../Seaplanes/docs/goals/GAME-STATE.md) owns queue/ownership and the [runbook](../../../Seaplanes/docs/goals/GAME-RUNBOOK.md) owns order/caps. Earlier dated audits retain their original scope. The [shore cost review](2026-09-08-shore-cost/README.md) measures a small material difference at two views and identifies about 10.3 ms of shadow-depth cost at boarding.

The earlier [forest distance and cost audit](2026-09-08-pine-motion/README.md) now adds46native camera samples and visibility controls. At the80m editor view, the64-tree group adds1.72–1.80ms GPU time while still showing sparse crowns. Expansion is deferred until canopy coverage and distant rendering improve. That diagnostic preserved its334actors and1215package bytes and consumed no visual change cycle.

The [final distant-canopy trial](2026-09-08-pine-forest-final/README.md) is rejected and parked at three of three cycles. Its lower GPU cost came with detached dark foliage patches in the far view. The earlier64 fine-branch pines and green tint are restored, explicitly saved and fresh-verified. All1,219non-map packages remain unchanged; the restored map is reserialized, total1,220packages. The five candidate assets remain unassigned. The subsequent pier structure pass is saved after cycle2/3; the later aircraft finish is also saved after cycle1/3.

The [saved shadow policy](2026-09-08-shadow-policy/README.md) reduces paired boarding editor GPU time by 2.947–2.985 ms (about 23%) while preserving shadows in six close/wide views. Fresh startup confirms the configuration. All335 actors/1251 Content bytes remain unchanged. This is rendering headroom for the remaining art work; the visual gate remains open. Coherent limestone source art is next, followed by the coarse forest. Previous cladding/flat-edge and canopy trial caps remain parked.

The [limestone source studies](2026-09-08-limestone-source/README.md) are rejected at source3/3. The final connected surface still resembles constructed stone; no candidate was imported or placed. Next is a coherent complete scanned-cliff representation, preserving real relief and resolving whole-wall joins before native adoption. These source trials do not change the saved world or pass the visual gate.

The [scanned wall source campaign](2026-09-08-scanned-wall-source/README.md) is also rejected at source3/3: better real relief still leaves separate slabs and poor joins. No native import or scene change occurred. Independent forest source qualification is next; cliffs and whole AAA quality remain open.

## What is saved

The production lagoon has clearer shallow/deep water colour, steeper terrain with matching collision, scanned cliff sections, textured sand and pier planks, a directional daylight rig, varied forest scale, fifteen coastal trees, fifteen shoreline rocks and581 grass clumps.64 repaired pines now replace existing rim trees while preserving their roots, rotations and heights. Fresh Unreal observation now verifies335saved actors, including the added pier understructure. The forest trial saved1215Content packages. Subsequent distant-canopy preparation adds five unassigned candidates, bringing the current total to1220. The rejected final trial restores the saved forest; the subsequent pier pass adds one native mesh and one actor, total1221packages. The aircraft finish subsequently adds 13 assets and changes nine visual component assignments, total 1,234 packages. All 1,220 previous non-map bytes are retained at that checkpoint. The later fittings pass adds17 assets and changes13 visual assignments, total1,251 packages; all1,233 prior non-map bytes remain.

These are partial improvements. Passing an import or persistence check does not establish
visual quality, a complete PSVR2 journey or headset performance.

![Saved lagoon continuity and aircraft](2026-09-08-shore-continuity/aircraft-three-quarter.png)
![Saved pier structure and lagoon view](2026-09-08-pier-structure/shore-side.png)
![Saved aerial view](2026-09-08-pine-forest-trial/aerial.png)

## Visual gaps, in order of impact

| Area | Current evidence | What a finished result needs |
|---|---|---|
| Forest and coastal foliage |64 saved rim pines have finer branches and a greener tint. Most forest crowns remain polygon lobes; coastal leaves are pale. Sparse pine crowns and the boundary to coarse trees remain visible. | Convincing varied forest forms and continuous near/far coverage, supported by moving LOD/stereo cost before broad replacement. |
| Limestone cliffs | Steeper walls and scanned relief help; repeated bands and abrupt scan edges dominate the pier view. Source inspection measures boundary gaps up to4.795m. A source taper failed its normal guard; the final native edge-extension trial produced dark flat strips and was restored. EF3 is parked3/3. | Irregular rock masses, believable strata and continuous joins. A later redesign must join scan relief to backing without flat skirts, preserve route clearance and improve native player views. Do not repeat the parked edge extension. |
| Water and shore | Turquoise shallows are present. The hard-edged beach/seabed colour border is corrected through shared sand bindings. Broadly uniform ripples, simple shore contact and outer shelf scalloping remain. Two-view material comparisons are complete; sparse camera captures retain the continuous colour. Continuous/stereo appearance remains open. Boarding shadow attribution and the saved cascade policy are complete. | Visible shallow seabed detail, depth variation, credible shoreline contact and readable reflections in motion. |
| Pier and aircraft | Timber planks, substantial posts, beams and braces are saved. The straight deck is still uniform; the red exterior now has panel seams and painted-surface detail, and the fittings now have attached mounts, float bracing, dark/wood finishes and a framed windscreen. The silhouette and cockpit remain simple. | Further weathering and convincing aircraft construction, finishes and cockpit presentation. Further aircraft shape and cockpit polish remain open; coherent limestone and forest source work are next. |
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
