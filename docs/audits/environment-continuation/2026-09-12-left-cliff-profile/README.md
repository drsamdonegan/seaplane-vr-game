# Left cliff profile — work in progress, 2026-09-12

The saved playable game remains **pier-cliff61-1** on both launchers. This checkpoint does not replace it or claim completed limestone/AAA acceptance.

Actual Unreal review of source64/native39 reduced the oversized left cliff shelves, but exposed thin blade-like protrusions and a smooth dark band at the cliff foot. Four views were inspected. The preview was rejected and restored; editor12536 closed cleanly. No collision binding or production map save occurred. The four imported39 assets remain unbound and are preserved in the evidence archive.

Source62 established a shared monotone Y deformation across the entrance support, left plateau, outer front and cave. A controlled source render isolated black flecks to transported custom normals. Source63 uses geometric normals in deformed regions and restricts added triangles to changing surfaces, reducing2,301,605triangles to1,213,388. Source64 reconciles54shared boundary points; maximum remaining source gap0.0344mm. All four native meshes pass full source/render topology, position, UV and normal correspondence: zero position error, UV error≤2.3842e-7, normal error≤0.003938.

Source65 changes the outward falloff after ray inspection showed surviving blades20–30m ahead of the fitted face. Source66 repairs its shared boundaries and is the **current source candidate**, saved in artifacts/environment/continuation/cliff-mass-v66/CliffMass.blend. Its four candidate clay views were inspected: the largest upper/lower blades are removed. This is source review only; smaller protrusions and the cliff-foot transition still need actual Unreal assessment. Source66 has1,213,436triangles; max source movement27.2324m and minimum Y derivative0.08. X/Z and surfaces below water remain fixed.

Tree roots are carried barycentrically with their supporting surfaces. The review records every candidate position and native displacement. A few roots fall under newly covering roofs and require explicit exposed-roof placement, with original burial preserved; the largest vertical change is8.0335m. Inspect these canopy contacts in the next native review. Do not apply the early source62 same-XY vertical offsets blindly.

**Next:** prepare/export66 for native40, review matching player/water-level views, and refine visible regressions. Preserve full underwater OuterCliff collision coverage: renderer231 is above-water-only;164/197 use full NavRuntime volumes. Plateau238 has separate171/204 roles; entrance360 uses156/190; cave358 uses150/184. The native profile retains an explicit collision-preparation guard. Only bind/save a visually selected shape with all corresponding contact and route checks, then verify fresh loading and package it. Water finish follows the cliffs. Physical PSVR2 testing remains user-reported complete.

Blender2560 owns the current saved source66 authoring session. Unreal/game processes are closed. Native profile39 is RESTORED; use cliff64-close-1 as the latest protected package receipt for the next candidate, including the four retained unbound39 assets.

The verified evidence.zip contains source62–66 bundles, native39 assets/readbacks, before/after views, raw successful and failed receipts, source tree/join reports and relevant scripts. index.json pins every archived file and the ZIP itself.
