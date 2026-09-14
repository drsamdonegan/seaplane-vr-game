# Fifty additional natural crowns retained

The compact island now retains 79 improved crowns: the previous 29 plus 50 A02–A05
replacements. These replace faceted canopy masses with finer leaves and branched trunks.
All 822 plant poses, the V25 terrain, enclosed lagoon, roofed arch and barrel jetty remain
unchanged. This is progress toward NI-AAA; 743 coarse plants remain.

| Before | Retained family |
|---|---|
| ![Original wooded rim](baseline-whole_island.png) | ![Fifty replacements](candidate-whole_island.png) |
| ![Original water-level rim](baseline-inner_wall.png) | ![Finer branches on changed crowns](candidate-inner_wall.png) |
| ![Original close canopy](baseline-tree_distance.png) | ![Replaced trees among unchanged neighbours](candidate-tree_distance.png) |

The improvement is local to the replaced crowns. Coarse neighbouring trees still dominate
some views. The bowl and cliff detail remain too regular, ground joins are exposed, and
water-edge artifacts and lighting need further work. Four rotations/fits of one source
are not four species; the next family should add meaningful shape variation.

## Saved source and map

- `canopy-v015/DriftwoodCove_Canopy.blend`:
  `6aa9f977a0c02eb369f58fbe4d79cc0a480e9f4b80120f2ee76d17404311fbf3`.
- `bough-family-v001/DriftwoodCove_BoughFamily.blend`:
  `3299758703b908d25a7c4b4a4c9fa79ee76e108352a0d5ca011069399783405b`.
- Map `L_IslandJourney_V1`:
  `2109acfbb8d58fecde429f2bef058028c8d3aadf219c512902a192c9f7ed1836`.
- Native `/Game/SeaplaneVR/Islands/Island02/BoughFamily_V1`: four meshes/four materials.
  Exact palette/material graphs from the previously qualified BoughCrown_V6; V5 atlas
  textures reused. All 16 source/export/native LOD checks passed.
- Full Blender world saved/reopened with 840 objects: 18 terrain and 822 plants.
  Exactly 50 mesh bindings changed; all transforms and other 772 plants preserved.

Source authoring first failed before save because a resolved D-drive texture could not
be made relative to a C-drive project alias. The output was still empty; the owned
temporary geometry was inspected and the immutable donor reopened. Known texture roots
now map to their project aliases. The second build and all exports passed. The failed
attempt and recovery are in the archive. No colour-encoding trials were repeated.

## Validation and limits

Six matched native views kept all 822 plants visible. Motion captured 68 sparse native
frames over a 60-degree arc and 35–65 m camera distance; frames 000/023/046/067 were
reviewed. Branch form held in those samples, with no conspicuous distant darkening
recurrence. Neighbours occlude some close views. This is finite mono evidence, not smooth
video, complete LOD coverage, played flight or stereo acceptance.

The aerial cost comparison used six balanced stages of 240 frames, retaining 230 per
stage for statistics. Three paired candidate-minus-baseline GPU medians were
−0.17390, +0.12490 and +0.11625 ms; candidate medians were 7.89725, 8.11005 and 8.14120 ms.
Base pass increased 0.0635–0.0696 ms, prepass 0.0380–0.0399 ms, and draw calls 23–24;
shadow time fell 0.16735–0.22220 ms. Overall timings vary. This supports only this limited
50-tree aerial upgrade and does not establish whole-canopy or 90 Hz VR performance.

Every trial restored its original bindings and completed a separate exact saved-map
reload. Each stage checked 50 instance bounds and 300 face-box queries. Retention changed
only the four declared HISM components; all other represented scene data was unchanged.
Separate check/save and fresh-editor audit passed 822 roots/bounds/poses, 105 cliff
contacts, 19 depths, 7 route sweeps and 16 jetty contacts. Home preservation remained
529 actors/1697 packages; destination inventory remained 41 actors.

![Saved aerial](retained-aerial.png)

![Freshly reopened roofed entrance](retained-arch.png)

All owned Blender/Unreal sessions closed cleanly; ports 8000/9876 were verified absent.
No C++ or Blueprint changes were made. The public launcher still selects the older
package; current packaging, final gameplay/VR/performance and user visual review remain.

## Reproducible checkpoint

[raw.zip](raw.zip) contains 309 payloads plus a SHA256 manifest, including source requests,
failed/successful attempts, native geometry receipts, comparisons, motion frames, six CSVs,
retention/readback evidence, ownership receipts and executed helper snapshots.
Archive SHA256 `6fa3d4ea6b88ea651296b560ee079ace6919642fbbeb423337a106cdc78dda8c`,
248786583 bytes. Every archived payload was read back and verified.
[Asset pins](archive-verification.json) identify the separately tracked source/native bytes.
Raw working evidence is `D:/SeaplaneVR-Authoring/new-island/aaa05-bough-family-source-1`;
staging and commit proof is in `aaa05-bough-family-checkpoint-1`.

The native/runtime trial recipes pin the former map `fdf8a39...` and coarse A02–A05
bindings. After retention they are historical evidence; use new recipes for the next
family. Continue from the single NEW-ISLAND block in [GAME-STATE](../../../goals/GAME-STATE.md).
