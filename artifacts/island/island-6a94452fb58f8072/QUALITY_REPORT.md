# QUALITY_REPORT.md

Build `island-6a94452fb58f8072` generated 2026-08-29T08:52:22.711107+00:00 from `blender/Island_Export.blend`.
Geometry quality: `final`.

## Summary

| Check | Result |
|---|---|
| Export objects | 46 |
| Total triangles | 3,906,856 |
| N-gons | PASS - 0 (all triangles) |
| Non-manifold edges | 58,186 |
| Open boundary edges | 58,186 |
| Loose vertices | PASS - none |
| Zero-area faces | PASS - none |
| Island winding (signed volume) | PASS - OUTWARD, 3,100,315 m3 |
| Concave shells flagged by the per-sector heuristic | 4 (expected: interior bowl sectors are concave, see note) |
| Missing UV channel | PASS - all meshes have UVs |
| Render meshes missing UV1 lightmap channel | PASS - none |
| Missing MASKS vertex colours | 0 meshes (collision proxies do not need them) |
| Non-identity transforms | PASS - all transforms applied |
| Placeholder objects in 13_EXPORT | PASS - none |
| Unsupported (floating) sectors | PASS - none |
| Foliage instances in scene | 20,271 |
| Cameras | 17 |
| Render arch centre clearance | 16.527 m |
| Vehicle arch centre clearance | 16.531 m |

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
| `SM_Island_Arch` | 66,448 | 864 | 864 | 0 | y | y | y |
| `SM_Island_Beach` | 4,793 | 489 | 489 | 0 | y | y | y |
| `SM_Island_Cave_L` | 103,463 | 1069 | 1069 | 0 | y | y | y |
| `SM_Island_Cave_R` | 106,627 | 1209 | 1209 | 0 | y | y | y |
| `SM_Island_DeepSeabed` | 410,126 | 2954 | 2954 | 0 | y | y | y |
| `SM_Island_EntranceSeabed` | 5,700 | 376 | 376 | 0 | y | y | y |
| `SM_Island_InteriorCliff_01` | 70,141 | 1149 | 1149 | 0 | y | y | y |
| `SM_Island_InteriorCliff_02` | 104,368 | 1650 | 1650 | 0 | y | y | y |
| `SM_Island_InteriorCliff_03` | 89,409 | 1427 | 1427 | 0 | y | y | y |
| `SM_Island_InteriorCliff_04` | 67,914 | 1062 | 1062 | 0 | y | y | y |
| `SM_Island_LagoonFloor` | 5,247 | 261 | 261 | 0 | y | y | y |
| `SM_Island_OuterCliff_F_L` | 135,981 | 1331 | 1331 | 0 | y | y | y |
| `SM_Island_OuterCliff_F_R` | 101,591 | 1087 | 1087 | 0 | y | y | y |
| `SM_Island_OuterCliff_L` | 330,643 | 2335 | 2335 | 0 | y | y | y |
| `SM_Island_OuterCliff_R` | 259,676 | 1886 | 1886 | 0 | y | y | y |
| `SM_Island_OuterCliff_Rear_L` | 336,863 | 2353 | 2353 | 0 | y | y | y |
| `SM_Island_OuterCliff_Rear_R` | 459,681 | 2691 | 2691 | 0 | y | y | y |
| `SM_Island_OuterShelf` | 74,134 | 1510 | 1510 | 0 | y | y | y |
| `SM_Island_Plateau_L` | 238,137 | 3445 | 3445 | 0 | y | y | y |
| `SM_Island_Plateau_R` | 336,930 | 3818 | 3818 | 0 | y | y | y |
| `SM_Island_Plateau_Rear` | 63,451 | 1427 | 1427 | 0 | y | y | y |
| `SM_Island_RearRidge` | 66,154 | 940 | 940 | 0 | y | y | y |
| `COLQ_SM_Island_Arch` | 6,643 | 389 | 389 | 0 | y | y | y |
| `COLQ_SM_Island_Beach` | 1,053 | 399 | 399 | 0 | y | y | y |
| `COLQ_SM_Island_Cave_L` | 10,345 | 567 | 567 | 0 | y | y | y |
| `COLQ_SM_Island_Cave_R` | 10,662 | 696 | 696 | 0 | y | y | y |
| `COLQ_SM_Island_DeepSeabed` | 41,012 | 1298 | 1298 | 0 | y | y | y |
| `COLQ_SM_Island_EntranceSeabed` | 570 | 268 | 268 | 0 | y | y | y |
| `COLQ_SM_Island_InteriorCliff_01` | 7,014 | 574 | 574 | 0 | y | y | y |
| `COLQ_SM_Island_InteriorCliff_02` | 10,436 | 920 | 920 | 0 | y | y | y |
| `COLQ_SM_Island_InteriorCliff_03` | 8,939 | 783 | 783 | 0 | y | y | y |
| `COLQ_SM_Island_InteriorCliff_04` | 6,790 | 536 | 536 | 0 | y | y | y |
| `COLQ_SM_Island_LagoonFloor` | 1,154 | 216 | 216 | 0 | y | y | y |
| `COLQ_SM_Island_OuterCliff_F_L` | 13,597 | 897 | 897 | 0 | y | y | y |
| `COLQ_SM_Island_OuterCliff_F_R` | 10,158 | 588 | 588 | 0 | y | y | y |
| `COLQ_SM_Island_OuterCliff_L` | 33,063 | 1667 | 1667 | 0 | y | y | y |
| `COLQ_SM_Island_OuterCliff_R` | 25,967 | 1197 | 1197 | 0 | y | y | y |
| `COLQ_SM_Island_OuterCliff_Rear_L` | 33,686 | 1454 | 1454 | 0 | y | y | y |
| `COLQ_SM_Island_OuterCliff_Rear_R` | 45,967 | 1703 | 1703 | 0 | y | y | y |
| `COLQ_SM_Island_OuterShelf` | 7,412 | 1198 | 1198 | 0 | y | y | y |
| `COLQ_SM_Island_Plateau_L` | 52,389 | 2641 | 2641 | 0 | y | y | y |
| `COLQ_SM_Island_Plateau_R` | 74,123 | 3051 | 3051 | 0 | y | y | y |
| `COLQ_SM_Island_Plateau_Rear` | 13,959 | 985 | 985 | 0 | y | y | y |
| `COLQ_SM_Island_RearRidge` | 6,615 | 691 | 691 | 0 | y | y | y |
| `COLV_IslandMass` | 44,076 | 0 | 0 | 0 | - | y | y |
| `COLV_SeabedShelf` | 3,749 | 135 | 135 | 0 | - | y | y |
