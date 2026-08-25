# QUALITY_REPORT.md

Generated 2026-08-24 19:32:52 from `blender/Island_Export.blend`.
Regenerate with `blender -b blender/Island_Export.blend --python scripts/15_quality.py`.

## Summary

| Check | Result |
|---|---|
| Export objects | 44 |
| Total triangles | 726,507 |
| N-gons | PASS - 0 (all triangles) |
| Non-manifold edges | 24,867 |
| Open boundary edges | 24,835 |
| Loose vertices | PASS - none |
| Zero-area faces | PASS - none |
| Island winding (signed volume) | PASS - OUTWARD, 1,919,972 m3 |
| Concave shells flagged by the per-sector heuristic | 4 (expected: interior bowl sectors are concave, see note) |
| Missing UV channel | PASS - all meshes have UVs |
| Missing MASKS vertex colours | 0 meshes (collision proxies do not need them) |
| Non-identity transforms | PASS - all transforms applied |
| Placeholder objects in 13_EXPORT | PASS - none |
| Unsupported (floating) sectors | PASS - none |
| Foliage instances in scene | 26,651 |
| Cameras | 16 |

### Note on normals

The definitive check is the **signed volume of the closed source solid** - it is
positive, so the winding is outward. The per-sector heuristic (area-weighted
dot of face normal against the direction away from the sector centre) reports the
interior cliff sectors as inward, which is what a correctly-wound *concave* shell
looks like. Those flags are expected, not defects.

### Note on boundary edges

The island solid is closed, but each **sector** is a cut piece of it, so every
sector legitimately has boundary edges where it meets its neighbours. What
matters is that the sectors reassemble without gaps - the cuts are shared
vertex-for-vertex because they are index splits of one source mesh, not
independent remeshes.

## Per-object

| Object | Tris | Non-manifold | Boundary | Zero-area | UV | VCol | Identity |
|---|---:|---:|---:|---:|:--:|:--:|:--:|
| `SM_Island_Arch` | 14,972 | 376 | 376 | 0 | y | y | y |
| `SM_Island_Beach` | 3,467 | 507 | 507 | 0 | y | y | y |
| `SM_Island_Cave_L` | 25,385 | 563 | 563 | 0 | y | y | y |
| `SM_Island_Cave_R` | 22,364 | 472 | 472 | 0 | y | y | y |
| `SM_Island_DeepSeabed` | 210,471 | 2117 | 2117 | 0 | y | y | y |
| `SM_Island_EntranceSeabed` | 3,164 | 228 | 228 | 0 | y | y | y |
| `SM_Island_InteriorCliff_01` | 7,715 | 599 | 599 | 0 | y | y | y |
| `SM_Island_InteriorCliff_02` | 53,030 | 1434 | 1434 | 0 | y | y | y |
| `SM_Island_InteriorCliff_03` | 26,875 | 805 | 805 | 0 | y | y | y |
| `SM_Island_InteriorCliff_04` | 7,134 | 532 | 532 | 0 | y | y | y |
| `SM_Island_LagoonFloor` | 5,062 | 250 | 250 | 0 | y | y | y |
| `SM_Island_OuterCliff_F_L` | 15,129 | 453 | 453 | 0 | y | y | y |
| `SM_Island_OuterCliff_F_R` | 10,265 | 359 | 359 | 0 | y | y | y |
| `SM_Island_OuterCliff_L` | 40,066 | 670 | 670 | 0 | y | y | y |
| `SM_Island_OuterCliff_R` | 40,330 | 716 | 716 | 0 | y | y | y |
| `SM_Island_OuterCliff_Rear_L` | 41,294 | 644 | 644 | 0 | y | y | y |
| `SM_Island_OuterCliff_Rear_R` | 26,318 | 862 | 862 | 0 | y | y | y |
| `SM_Island_OuterShelf` | 34,164 | 1138 | 1138 | 0 | y | y | y |
| `SM_Island_Plateau_L` | 36,229 | 991 | 991 | 0 | y | y | y |
| `SM_Island_Plateau_R` | 29,011 | 917 | 917 | 0 | y | y | y |
| `SM_Island_Plateau_Rear` | 4,475 | 435 | 435 | 0 | y | y | y |
| `SM_Island_RearRidge` | 13,976 | 326 | 326 | 0 | y | y | y |
| `COL_SM_Island_Arch` | 1,496 | 148 | 148 | 0 | y | y | y |
| `COL_SM_Island_Beach` | 762 | 420 | 420 | 0 | y | y | y |
| `COL_SM_Island_Cave_L` | 2,538 | 377 | 376 | 0 | y | y | y |
| `COL_SM_Island_Cave_R` | 2,235 | 315 | 313 | 0 | y | y | y |
| `COL_SM_Island_EntranceSeabed` | 315 | 145 | 145 | 0 | y | y | y |
| `COL_SM_Island_InteriorCliff_01` | 771 | 472 | 471 | 0 | y | y | y |
| `COL_SM_Island_InteriorCliff_02` | 5,303 | 977 | 973 | 0 | y | y | y |
| `COL_SM_Island_InteriorCliff_03` | 2,687 | 658 | 657 | 0 | y | y | y |
| `COL_SM_Island_InteriorCliff_04` | 712 | 441 | 440 | 0 | y | y | y |
| `COL_SM_Island_LagoonFloor` | 1,112 | 228 | 228 | 0 | y | y | y |
| `COL_SM_Island_OuterCliff_F_L` | 1,511 | 294 | 293 | 0 | y | y | y |
| `COL_SM_Island_OuterCliff_F_R` | 1,026 | 220 | 220 | 0 | y | y | y |
| `COL_SM_Island_OuterCliff_L` | 4,005 | 472 | 471 | 0 | y | y | y |
| `COL_SM_Island_OuterCliff_R` | 4,033 | 509 | 507 | 0 | y | y | y |
| `COL_SM_Island_OuterCliff_Rear_L` | 4,128 | 400 | 398 | 0 | y | y | y |
| `COL_SM_Island_OuterCliff_Rear_R` | 2,631 | 580 | 577 | 0 | y | y | y |
| `COL_SM_Island_OuterShelf` | 3,415 | 899 | 899 | 0 | y | y | y |
| `COL_SM_Island_Plateau_L` | 7,970 | 711 | 710 | 0 | y | y | y |
| `COL_SM_Island_Plateau_R` | 6,381 | 708 | 705 | 0 | y | y | y |
| `COL_SM_Island_Plateau_Rear` | 983 | 324 | 321 | 0 | y | y | y |
| `COL_SM_Island_RearRidge` | 1,397 | 170 | 169 | 0 | y | y | y |
| `UCX_SM_Island_DeepSeabed_00` | 200 | 5 | 0 | 0 | y | y | y |
