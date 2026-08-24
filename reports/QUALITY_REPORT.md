# QUALITY_REPORT.md

Generated 2026-08-24 11:50:00 from `blender/Island_Export.blend`.
Regenerate with `blender -b blender/Island_Export.blend --python scripts/15_quality.py`.

## Summary

| Check | Result |
|---|---|
| Export objects | 44 |
| Total triangles | 770,582 |
| N-gons | PASS - 0 (all triangles) |
| Non-manifold edges | 24,808 |
| Open boundary edges | 24,752 |
| Loose vertices | PASS - none |
| Zero-area faces | PASS - none |
| Island winding (signed volume) | PASS - OUTWARD, 1,623,849 m3 |
| Concave shells flagged by the per-sector heuristic | 6 (expected: interior bowl sectors are concave, see note) |
| Missing UV channel | PASS - all meshes have UVs |
| Missing MASKS vertex colours | 0 meshes (collision proxies do not need them) |
| Non-identity transforms | PASS - all transforms applied |
| Placeholder objects in 13_EXPORT | PASS - none |
| Unsupported (floating) sectors | PASS - none |
| Foliage instances in scene | 33,178 |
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
| `SM_Island_Arch` | 16,900 | 474 | 474 | 0 | y | y | y |
| `SM_Island_Beach` | 327 | 121 | 121 | 0 | y | y | y |
| `SM_Island_Cave_L` | 22,995 | 601 | 601 | 0 | y | y | y |
| `SM_Island_Cave_R` | 18,651 | 437 | 437 | 0 | y | y | y |
| `SM_Island_DeepSeabed` | 210,471 | 2117 | 2117 | 0 | y | y | y |
| `SM_Island_EntranceSeabed` | 3,201 | 225 | 225 | 0 | y | y | y |
| `SM_Island_InteriorCliff_01` | 9,651 | 417 | 417 | 0 | y | y | y |
| `SM_Island_InteriorCliff_02` | 45,327 | 1347 | 1347 | 0 | y | y | y |
| `SM_Island_InteriorCliff_03` | 28,699 | 651 | 651 | 0 | y | y | y |
| `SM_Island_InteriorCliff_04` | 8,452 | 386 | 386 | 0 | y | y | y |
| `SM_Island_LagoonFloor` | 7,771 | 279 | 279 | 0 | y | y | y |
| `SM_Island_OuterCliff_F_L` | 19,689 | 683 | 683 | 0 | y | y | y |
| `SM_Island_OuterCliff_F_R` | 12,027 | 463 | 463 | 0 | y | y | y |
| `SM_Island_OuterCliff_L` | 53,183 | 935 | 935 | 0 | y | y | y |
| `SM_Island_OuterCliff_R` | 51,709 | 955 | 955 | 0 | y | y | y |
| `SM_Island_OuterCliff_Rear_L` | 51,232 | 746 | 746 | 0 | y | y | y |
| `SM_Island_OuterCliff_Rear_R` | 33,545 | 1127 | 1127 | 0 | y | y | y |
| `SM_Island_OuterShelf` | 34,558 | 1138 | 1138 | 0 | y | y | y |
| `SM_Island_Plateau_L` | 39,458 | 1084 | 1084 | 0 | y | y | y |
| `SM_Island_Plateau_R` | 30,832 | 1006 | 1006 | 0 | y | y | y |
| `SM_Island_Plateau_Rear` | 4,098 | 326 | 326 | 0 | y | y | y |
| `SM_Island_RearRidge` | 7,725 | 207 | 207 | 0 | y | y | y |
| `COL_SM_Island_Arch` | 1,690 | 291 | 290 | 0 | y | y | y |
| `COL_SM_Island_Beach` | 71 | 76 | 75 | 0 | y | y | y |
| `COL_SM_Island_Cave_L` | 2,299 | 351 | 349 | 0 | y | y | y |
| `COL_SM_Island_Cave_R` | 1,865 | 236 | 235 | 0 | y | y | y |
| `COL_SM_Island_EntranceSeabed` | 320 | 140 | 140 | 0 | y | y | y |
| `COL_SM_Island_InteriorCliff_01` | 964 | 279 | 276 | 0 | y | y | y |
| `COL_SM_Island_InteriorCliff_02` | 4,531 | 871 | 869 | 0 | y | y | y |
| `COL_SM_Island_InteriorCliff_03` | 2,868 | 464 | 462 | 0 | y | y | y |
| `COL_SM_Island_InteriorCliff_04` | 844 | 268 | 268 | 0 | y | y | y |
| `COL_SM_Island_LagoonFloor` | 1,709 | 247 | 247 | 0 | y | y | y |
| `COL_SM_Island_OuterCliff_F_L` | 1,967 | 445 | 443 | 0 | y | y | y |
| `COL_SM_Island_OuterCliff_F_R` | 1,202 | 211 | 208 | 0 | y | y | y |
| `COL_SM_Island_OuterCliff_L` | 5,318 | 622 | 616 | 0 | y | y | y |
| `COL_SM_Island_OuterCliff_R` | 5,169 | 580 | 571 | 0 | y | y | y |
| `COL_SM_Island_OuterCliff_Rear_L` | 5,122 | 436 | 430 | 0 | y | y | y |
| `COL_SM_Island_OuterCliff_Rear_R` | 3,354 | 693 | 688 | 0 | y | y | y |
| `COL_SM_Island_OuterShelf` | 3,455 | 901 | 901 | 0 | y | y | y |
| `COL_SM_Island_Plateau_L` | 8,679 | 832 | 829 | 0 | y | y | y |
| `COL_SM_Island_Plateau_R` | 6,783 | 815 | 813 | 0 | y | y | y |
| `COL_SM_Island_Plateau_Rear` | 900 | 223 | 220 | 0 | y | y | y |
| `COL_SM_Island_RearRidge` | 771 | 97 | 97 | 0 | y | y | y |
| `UCX_SM_Island_DeepSeabed_00` | 200 | 5 | 0 | 0 | y | y | y |
