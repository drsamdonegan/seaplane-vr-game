# Near-leaf geometry prototype — AAA187

The delivered H182 islands remain unchanged. This pass produces one separate,
unassigned mature-tree prototype with 18,512 fewer near triangles (7.16%). It keeps
every authored leaf component and the existing canopy placements. The reviewed
pilot retains the canopy's fullness; no frame-time improvement is claimed.

## Source authoring

Official Blender Lab MCP inspected the exact TwigContinuity01 source and its
CrownPrototypeV2 parent. The parent retains 35,885 original leaf polygons, including
6,867 triangles. These are authored components, not a count of biological leaves.
Their positions, UVs and corner normals match the current near tree. Original
source files were never saved over.

R1 removed outline vertices within a 4 mm chord tolerance, retaining at least five
vertices on larger polygons and protecting shape/UV extrema. Whole-polygon
re-triangulation then changed curved interiors: 1,615,866 symmetric surface samples
found up to 24.96 mm displacement and 76.52 degrees of interpolated normal change.
R1 was rejected before native import; its source remains reproducible evidence.

R2 starts with the original triangles and locally collapses only proposed boundary
edges. It rejects UV winding reversals and sampled surface errors over 4 mm. Kept
vertex positions, UVs and corner normals remain original; unchanged triangles and
all bark/twig data remain exact. It retains all 35,885 components, modifies 13,785,
and reduces 258,427 triangles to 239,915. Leaf triangles alone fall from 240,077 to
221,565. Overall used-vertex bounds stay exact.

Independent bidirectional sampling covers 1,514,772 vertex, edge-midpoint and
centroid positions on corresponding components. Maximum surface deviation is
3.9998 mm in source space, before instance scaling. The median of the
**per-component maximum** normal deviations is 9.12
degrees; the largest is 76.16 degrees. UV deviation reaches 0.0212. These are
sampled measurements, not continuous error bounds or unchanged-shading proof.
The source is saved and reopened as `local/NearLeafGeometry02.blend`, SHA256
`55d1795dfe0e4bdb84c7afc86375329b3386385fa47ef42e438f272b62218a2c`.

## Native import and review

Unreal MCP editor 15616 inspected the exact 625-actor H182 world. A duplicate of
the current CrownLOD01 WoodLite01 mesh received only the R2 LOD0 export. It was
saved under `NearLeafGeometry_V1Trial/SM_Island02_NearLeafGeometry02`.
Full native metadata preserves materials, slots, bounds, build settings, collision,
screen thresholds and Nanite state. All three distant render buffers are exact.
Bark and twig section positions, indices, normals, UVs and tangents are also exact.
Neither near mesh has vertex colors.

Every imported triangle matches the Blender export with preserved winding and
multiplicity: zero position error, UV error below 5.2e-8, and native normal
quantization below 0.384 degrees. This proves the intended import, not equivalence
between the simplified and original leaf surfaces.

Only `NAV_Veg_SM_Veg_broadleaf_a_00` (281 plants) temporarily used the candidate.
Full-world comparisons allowed only that mesh binding. Materials, transforms,
wind, shadows, custom data and LOD/cull settings remained unchanged.

Actually inspected images:

- `baseline-{leaf,crown,aerial}-1.png` and `candidate-{leaf,crown,aerial}-1.png`.
- `restored-leaf-1.png`, a second original-mesh close-up.
- `aaa187-motion-{baseline,candidate}/native-014.png` and `native-022.png`.

The first original close-up had softer surface detail. The later original capture
reproduced the sharper detail seen on the candidate, so the large initial
difference is consistent with texture settling and must not be attributed solely
to simplification. Settled and moving samples show small local leaf differences,
without conspicuous gaps or a thinner canopy. They do not establish pixel identity
or approval of every lighting condition. Whole-island aerials mainly exercise the
unchanged distant models.

Two real 12-second editor camera approaches each yielded 24 sparse native captures.
All 48 actual camera positions/rotations and image hashes match the declared path.
The callbacks restored the camera, viewport and editor performance settings.
Only the listed motion samples were viewed; this is not continuous-video approval,
an aircraft journey, a performance measurement, or headset validation.

## Decision and continuation

Retain R2 as an unassigned working prototype. Do not promote it from this one-group
review or claim that 7.16% fewer triangles means 7.16% faster frames. Native saved
asset validation in a fresh editor and broader views remain pending.

Next, verify that the same bounded source operation applies to the other mature
tree variants, retaining each variant's shapes and materials. Extend in small
batches, then compare the full home canopy with bracketing original/candidate/
original GPU measurements on the established home approach. Retain the change
only if the gain exceeds measurement variation and the artwork stays consistent.
Do not substitute one tree shape across the family, reduce plant count, alter
displacement bounds, force distant LODs, or remove shadows to obtain a result.

The original full world was restored and reloaded before closing the editor.
The package and both launchers still select `new-island-sky-seam-1`; no new package
was created. `preservation.json` records source/native/package/unrelated-file
checks and released owners. Full AAA, input-driven journey, physical headset
acceptance and the separate publication/LFS issue remain open.
