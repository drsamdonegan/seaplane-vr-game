# Connected cliff checkpoint — source54 / native31

The right entrance's thin projecting upper shelves now join a continuous supporting cliff face through the waterline. A shared deformation covers the entrance, outer front, plateau and cliff foot. The exposed plateau rock now matches the limestone on all three plateau renderers, with the existing forest-litter layer retained on flatter ground. This is an intermediate art improvement; cliffs and the requested shallow-water finish remain incomplete.

The production map contains 521 actors and 1,570 project packages. Its SHA-256 is `b3fb3c6e38a6aa3004123cca7829976cc42abed0fca6e8a750b79fddb74a3660`. The accepted source is `artifacts/environment/continuation/cliff-mass-v54/CliffMass.blend`, SHA-256 `ab48fb643b08b31fcc9870aeaab4e41c18f12c41f92f758ebb8053847d7254f3`. Four native meshes and two material assets are in `ContinuousCliff_V31`. The new output directory is a junction to D; no existing content was moved or deleted.

| Part | Renderer | Existing traversal / aircraft colliders | Triangles |
|---|---:|---|---:|
| EntranceUpper | 360 | 156 / 190 | 280,571 |
| OuterFront_R | 359 | 165 / 198 | 787,471 |
| Plateau_R | 239 | 172 / 205 | 225,052 |
| Cave_R | 357 | 151 / 185 | 639,441 |

The three plateau renderers 238, 239 and 240 use the new limestone/litter material. Seventy-five visible tree origins move vertically with their new ground, preserving their prior relative burial; the largest adjustment is 4.8817 m. Other world state, including aircraft, cockpit, controls, transforms and original hidden sectors, passes the complete observed-world comparison.

Source50 and51 were rejected because their limited height bands produced awkward supporting columns or hanging lower bulges. Source52 extends through the cliff foot. Source53 repairs 11 invalid shading corners at one plateau vertex, with geometry and UVs unchanged. Source54 reconciles 24 boundary vertices: the maximum measured shared-edge gap falls from 3.4317 cm to 0.03105 mm. Raw studies and corrections are preserved in the indexed archive.

All four imported source/render buffers independently match the FBXs: zero position error, UV error at most 2.3842e-7 and normal-component error at most 0.003938. Fresh editor7040 reproduces the exact source/render buffer hashes after editor14860 saved the integrated scene. Collision checks cover 3,600 role-specific rays, 452 positive hits, four clear route sweeps per part and all75 changed tree-ground contacts. Fresh loading reports zero unbuilt light and primitive interactions. These are affected-contract checks, not a played journey.

Eight geometry views, three right-plateau material views, three adjoining-material views and four fresh views were inspected. The finite native approach captured22 sparse mono images; frames0,6,12,21 were inspected. This is not continuous video or stereo evidence. The user's physical PSVR2 testing remains user-reported complete.

Cost is **inconclusive, with a possible beach increase**. Three balanced candidate GPU medians at the beach were24.2975 /19.3413 /18.0706 ms, with deltas+3.7617 /+1.6384 /+0.09285 ms. Close medians were29.9751 /31.3595 /31.90885 ms, with deltas−5.1158 /−0.3425 /+1.42745 ms. Both finite campaigns restored the preview. No negligible-cost, speedup or target-budget claim is made. `cost_verified` means the evidence was reviewed; its explicit inconclusive verdict remains in the profile.

The plateau candidate currently has denser LOD0-only geometry in place of the prior four LODs. Native navigation export warns about high triangle counts on the exact collision surfaces; warnings were retained. Geometry/LOD cost and shader expense remain optimization work. The close beach-back view still shows repeated surface motifs; the next cliff-material pass must address those. Small crown knobs and broad ledges remain visible. Water still lacks the requested clear, teal and deep-blue transitions, foam and visible submerged detail at player height.

Both playtest launchers still select `D:/SeaplaneVR-Builds/cliff-entrance43-1/archive/Windows`. Source49 and54 are saved authoring improvements and are not yet in that package. Build and verify a combined replacement before changing either selector.

`index.json` maps original evidence paths to content-addressed ZIP payloads; `archive.json` records the verified archive hash. Accepted54 source and exports are versioned separately. Raw native readbacks, source studies, requests, captures, timing CSVs and the exact recipe/profile snapshots are preserved. The comparison PNGs show the former and freshly reopened crown/roof views.
