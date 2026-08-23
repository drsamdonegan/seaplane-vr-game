# QUALITY_REPORT.md

Generated 2026-08-23 21:46:26 from `blender/Island_Export.blend`.
Regenerate with `blender -b blender/Island_Export.blend --python scripts/15_quality.py`.

## Summary

| Check | Result |
|---|---|
| Export objects | 44 |
| Total triangles | 759,761 |
| N-gons | PASS - 0 (all triangles) |
| Non-manifold edges | 23,925 |
| Open boundary edges | 23,875 |
| Loose vertices | PASS - none |
| Zero-area faces | FAIL - 1 |
| Island winding (signed volume) | PASS - OUTWARD, 1,742,631 m3 |
| Concave shells flagged by the per-sector heuristic | 6 (expected: interior bowl sectors are concave, see note) |
| Missing UV channel | PASS - all meshes have UVs |
| Missing MASKS vertex colours | 0 meshes (collision proxies do not need them) |
| Non-identity transforms | PASS - all transforms applied |
| Placeholder objects in 13_EXPORT | PASS - none |
| Unsupported (floating) sectors | PASS - none |
| Foliage instances in scene | 27,909 |
| Cameras | 13 |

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
| `SM_Island_Arch` | 16,202 | 402 | 402 | 0 | y | y | y |
| `SM_Island_Beach` | 6,094 | 576 | 576 | 0 | y | y | y |
| `SM_Island_Cave_L` | 29,301 | 663 | 663 | 0 | y | y | y |
| `SM_Island_Cave_R` | 27,606 | 576 | 576 | 0 | y | y | y |
| `SM_Island_DeepSeabed` | 193,050 | 2220 | 2220 | 0 | y | y | y |
| `SM_Island_EntranceSeabed` | 2,446 | 204 | 204 | 0 | y | y | y |
| `SM_Island_InteriorCliff_01` | 9,075 | 501 | 501 | 0 | y | y | y |
| `SM_Island_InteriorCliff_02` | 31,109 | 707 | 707 | 0 | y | y | y |
| `SM_Island_InteriorCliff_03` | 32,677 | 681 | 681 | 0 | y | y | y |
| `SM_Island_InteriorCliff_04` | 8,127 | 521 | 521 | 0 | y | y | y |
| `SM_Island_LagoonFloor` | 6,776 | 262 | 262 | 0 | y | y | y |
| `SM_Island_OuterCliff_F_L` | 18,579 | 485 | 485 | 0 | y | y | y |
| `SM_Island_OuterCliff_F_R` | 12,429 | 467 | 467 | 0 | y | y | y |
| `SM_Island_OuterCliff_L` | 45,776 | 846 | 846 | 0 | y | y | y |
| `SM_Island_OuterCliff_R` | 44,555 | 821 | 821 | 0 | y | y | y |
| `SM_Island_OuterCliff_Rear_L` | 47,273 | 765 | 765 | 0 | y | y | y |
| `SM_Island_OuterCliff_Rear_R` | 38,490 | 648 | 648 | 0 | y | y | y |
| `SM_Island_OuterShelf` | 47,962 | 1268 | 1268 | 0 | y | y | y |
| `SM_Island_Plateau_L` | 36,644 | 1112 | 1112 | 1 | y | y | y |
| `SM_Island_Plateau_R` | 32,510 | 940 | 940 | 0 | y | y | y |
| `SM_Island_Plateau_Rear` | 3,106 | 342 | 342 | 0 | y | y | y |
| `SM_Island_RearRidge` | 8,822 | 214 | 214 | 0 | y | y | y |
| `COL_SM_Island_Arch` | 1,619 | 172 | 171 | 0 | y | y | y |
| `COL_SM_Island_Beach` | 1,340 | 442 | 442 | 0 | y | y | y |
| `COL_SM_Island_Cave_L` | 2,930 | 406 | 406 | 0 | y | y | y |
| `COL_SM_Island_Cave_R` | 2,760 | 349 | 348 | 0 | y | y | y |
| `COL_SM_Island_EntranceSeabed` | 243 | 133 | 133 | 0 | y | y | y |
| `COL_SM_Island_InteriorCliff_01` | 907 | 247 | 245 | 0 | y | y | y |
| `COL_SM_Island_InteriorCliff_02` | 3,110 | 331 | 328 | 0 | y | y | y |
| `COL_SM_Island_InteriorCliff_03` | 3,267 | 360 | 357 | 0 | y | y | y |
| `COL_SM_Island_InteriorCliff_04` | 812 | 337 | 332 | 0 | y | y | y |
| `COL_SM_Island_LagoonFloor` | 1,489 | 221 | 221 | 0 | y | y | y |
| `COL_SM_Island_OuterCliff_F_L` | 1,856 | 319 | 318 | 0 | y | y | y |
| `COL_SM_Island_OuterCliff_F_R` | 1,241 | 341 | 339 | 0 | y | y | y |
| `COL_SM_Island_OuterCliff_L` | 4,576 | 620 | 620 | 0 | y | y | y |
| `COL_SM_Island_OuterCliff_R` | 4,454 | 610 | 608 | 0 | y | y | y |
| `COL_SM_Island_OuterCliff_Rear_L` | 4,726 | 479 | 478 | 0 | y | y | y |
| `COL_SM_Island_OuterCliff_Rear_R` | 3,849 | 375 | 371 | 0 | y | y | y |
| `COL_SM_Island_OuterShelf` | 4,796 | 946 | 946 | 0 | y | y | y |
| `COL_SM_Island_Plateau_L` | 8,061 | 904 | 899 | 0 | y | y | y |
| `COL_SM_Island_Plateau_R` | 7,152 | 727 | 726 | 0 | y | y | y |
| `COL_SM_Island_Plateau_Rear` | 682 | 256 | 252 | 0 | y | y | y |
| `COL_SM_Island_RearRidge` | 881 | 111 | 111 | 0 | y | y | y |
| `UCX_SM_Island_DeepSeabed_00` | 401 | 18 | 3 | 0 | y | y | y |
