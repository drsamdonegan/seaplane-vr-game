# QUALITY_REPORT.md

Generated 2026-08-23 21:39:41 from `blender/Island_Export.blend`.
Regenerate with `blender -b blender/Island_Export.blend --python scripts/15_quality.py`.

## Summary

| Check | Result |
|---|---|
| Export objects | 44 |
| Total triangles | 759,854 |
| N-gons | PASS - 0 (all triangles) |
| Non-manifold edges | 23,520 |
| Open boundary edges | 23,470 |
| Loose vertices | PASS - none |
| Zero-area faces | FAIL - 4 |
| Meshes with inward-facing normals | FAIL - 6 meshes |
| Missing UV channel | PASS - all meshes have UVs |
| Missing MASKS vertex colours | 0 meshes (collision proxies do not need them) |
| Non-identity transforms | PASS - all transforms applied |
| Placeholder objects in 13_EXPORT | PASS - none |
| Sectors entirely above the waterline (floating) | FAIL - SM_Island_RearRidge |
| Foliage instances in scene | 27,909 |
| Cameras | 13 |

### Note on boundary edges

The island solid is closed, but each **sector** is a cut piece of it, so every
sector legitimately has boundary edges where it meets its neighbours. What
matters is that the sectors reassemble without gaps - the cuts are shared
vertex-for-vertex because they are index splits of one source mesh, not
independent remeshes.

## Per-object

| Object | Tris | Non-manifold | Boundary | Zero-area | UV | VCol | Identity |
|---|---:|---:|---:|---:|:--:|:--:|:--:|
| `SM_Island_Arch` | 16,204 | 400 | 400 | 0 | y | y | y |
| `SM_Island_Beach` | 6,094 | 576 | 576 | 0 | y | y | y |
| `SM_Island_Cave_L` | 29,308 | 644 | 644 | 1 | y | y | y |
| `SM_Island_Cave_R` | 27,614 | 556 | 556 | 0 | y | y | y |
| `SM_Island_DeepSeabed` | 193,050 | 2220 | 2220 | 0 | y | y | y |
| `SM_Island_EntranceSeabed` | 2,446 | 204 | 204 | 0 | y | y | y |
| `SM_Island_InteriorCliff_01` | 9,075 | 501 | 501 | 0 | y | y | y |
| `SM_Island_InteriorCliff_02` | 31,122 | 672 | 672 | 0 | y | y | y |
| `SM_Island_InteriorCliff_03` | 32,681 | 671 | 671 | 2 | y | y | y |
| `SM_Island_InteriorCliff_04` | 8,128 | 518 | 518 | 0 | y | y | y |
| `SM_Island_LagoonFloor` | 6,776 | 262 | 262 | 0 | y | y | y |
| `SM_Island_OuterCliff_F_L` | 18,580 | 482 | 482 | 0 | y | y | y |
| `SM_Island_OuterCliff_F_R` | 12,433 | 457 | 457 | 0 | y | y | y |
| `SM_Island_OuterCliff_L` | 45,784 | 826 | 826 | 0 | y | y | y |
| `SM_Island_OuterCliff_R` | 44,561 | 807 | 807 | 0 | y | y | y |
| `SM_Island_OuterCliff_Rear_L` | 47,287 | 727 | 727 | 0 | y | y | y |
| `SM_Island_OuterCliff_Rear_R` | 38,497 | 627 | 627 | 0 | y | y | y |
| `SM_Island_OuterShelf` | 47,962 | 1268 | 1268 | 0 | y | y | y |
| `SM_Island_Plateau_L` | 36,648 | 1102 | 1102 | 1 | y | y | y |
| `SM_Island_Plateau_R` | 32,512 | 934 | 934 | 0 | y | y | y |
| `SM_Island_Plateau_Rear` | 3,106 | 342 | 342 | 0 | y | y | y |
| `SM_Island_RearRidge` | 8,823 | 211 | 211 | 0 | y | y | y |
| `COL_SM_Island_Arch` | 1,619 | 170 | 169 | 0 | y | y | y |
| `COL_SM_Island_Beach` | 1,340 | 442 | 442 | 0 | y | y | y |
| `COL_SM_Island_Cave_L` | 2,929 | 389 | 389 | 0 | y | y | y |
| `COL_SM_Island_Cave_R` | 2,761 | 332 | 331 | 0 | y | y | y |
| `COL_SM_Island_EntranceSeabed` | 243 | 133 | 133 | 0 | y | y | y |
| `COL_SM_Island_InteriorCliff_01` | 907 | 247 | 245 | 0 | y | y | y |
| `COL_SM_Island_InteriorCliff_02` | 3,112 | 301 | 298 | 0 | y | y | y |
| `COL_SM_Island_InteriorCliff_03` | 3,268 | 351 | 348 | 0 | y | y | y |
| `COL_SM_Island_InteriorCliff_04` | 811 | 334 | 329 | 0 | y | y | y |
| `COL_SM_Island_LagoonFloor` | 1,489 | 221 | 221 | 0 | y | y | y |
| `COL_SM_Island_OuterCliff_F_L` | 1,857 | 316 | 315 | 0 | y | y | y |
| `COL_SM_Island_OuterCliff_F_R` | 1,242 | 334 | 332 | 0 | y | y | y |
| `COL_SM_Island_OuterCliff_L` | 4,578 | 602 | 602 | 0 | y | y | y |
| `COL_SM_Island_OuterCliff_R` | 4,455 | 599 | 597 | 0 | y | y | y |
| `COL_SM_Island_OuterCliff_Rear_L` | 4,728 | 443 | 442 | 0 | y | y | y |
| `COL_SM_Island_OuterCliff_Rear_R` | 3,849 | 355 | 351 | 0 | y | y | y |
| `COL_SM_Island_OuterShelf` | 4,796 | 946 | 946 | 0 | y | y | y |
| `COL_SM_Island_Plateau_L` | 8,062 | 895 | 890 | 0 | y | y | y |
| `COL_SM_Island_Plateau_R` | 7,152 | 721 | 720 | 0 | y | y | y |
| `COL_SM_Island_Plateau_Rear` | 682 | 256 | 252 | 0 | y | y | y |
| `COL_SM_Island_RearRidge` | 882 | 108 | 108 | 0 | y | y | y |
| `UCX_SM_Island_DeepSeabed_00` | 401 | 18 | 3 | 0 | y | y | y |
