# Conditioned crease topology

Version4 retains Cage 3's monotone chart and exact crease cutting. It collapses only eligible inserted edges shorter than0.5 mm with a manifold link test and positive-orientation/area checks. Every existing vertex position stays exact; removed indices remain unused bookkeeping vertices. Protected cap, UV-seam and unchanged vertices cannot be removed. The two meshes lose36/18 triangles, while their UV seam sets remain14970/15219.

The source saves/reopens at b21c13b0b3766d48c9de9e59baf2285863f67e03341b900ef509e169519c8569. The per-mesh conditioning logs record every operation and rejected boundary. The conditioning seam test compares against Cage 3, not a newly run complete canonical-to-clipped seam proof. Tiny protected faces and unstable flat normals remain; Cage 5 keeps this geometry and corrects those shading normals. Cage 4 was not exported or imported into Unreal. Neither version is retained as finished art.
