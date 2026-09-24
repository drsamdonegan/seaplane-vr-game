# Clustered submerged limestone — AAA30

DriftwoodCove_ReefClusters01.blend replaces 124 rounded underwater proxies with 599
fractured limestone pieces in 20 deterministic groups: 18 large, 41 medium and 540 small.
Four authored tabular/chipped meshes have 288 vertices and 572 triangles each. All 7,910
other master-source objects retain their full observed geometry/material/transform signatures.
Tree runtime authority remains CrownLOD01, not the older proxies in the master source.

Recipe seed300919, radius/spacing/size/depth limits live in recipe.json. Source authoring,
save/reopen and FBX exports used official Blender MCP. First293-stone attempt failed the
300 minimum count sanity check; it was inspected then discarded unsaved. Increasing the
per-cluster placement attempts from45 to105 produced599 pieces; the threshold was not changed.
The actual172,512 transformed vertices avoid the19m-halfwidth route and34x31m turn ellipse.
Minimum strip margin.321423m; minimum ellipse equation1.59559. Highest point-.682304m,
maximum exposed height.306607m. This geometry proof does not establish played taxi acceptance.

Import through serial official Unreal MCP ART_ROCK_PATCH_REEF_CLUSTERS1_*.
The first Interchange import had an unexpected source-derived name. Inspect proved one
572-triangle mesh; source positions and triangle topology then matched exactly. That
unreferenced partial was renamed, not deleted, and the remaining meshes were imported,
verified and named similarly. Every rendered imported vertex position had zero error
against the expected source vertices; triangle correspondence was exact. No external assets.

Only four existing ReefShelf HISM mesh/instance populations change. Full593-actor observed
world matches otherwise; source-to-native instance positions exact, quaternions/scales within
floating precision. Existing M_ReefStone01, seed260919, culling, NoCollision and no shadows
remain. Assets explicitly saved; save8540/fresh11376 verified map and all four packages.
BuiltData, trees, accepted cliffs/dry beach, water/Reflection09, jetty/home/controls unchanged.
No new reflection bake is needed for these wholly submerged objects. No C++/Blueprint edits.

Before/candidate reef still and three sparse motion samples each were inspected, plus
candidate wide lagoon and beach views. Flatter stones and associated fragments improve the
shore dressing, but some bright tops remain conspicuous. The shelf band, foliage card noise
and known arch water band remain open. Working revision only; full NI-AAA remains active.

Two600-frame editor samples per arrangement at the same reef camera: original GPU medians
13.3289/13.3120ms, candidate13.3335/13.6453ms. Draw calls529→516 at this view; extra geometry
raises basepass median roughly.06ms. Separate before/after runs, not ABAB or VR evidence.
Use saved-manifest.json and the audit for current package delivery; never rerun an import
on existing targets without inspecting the current inventory and retained failure receipts.
