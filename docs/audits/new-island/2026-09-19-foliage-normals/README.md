# Foliage crown lighting — working revision

The treetops now shade as more coherent crowns while preserving their individual leaf
outlines, colours and placements. Aerial and close views benefit most; the change is subtler
from inside the lagoon. Fine twig edges and some leaf noise remain. This advances the active
AAA environment goal; it does not complete it.

![Packaged aerial](packaged-whole_island.png)

![Packaged foliage](packaged-canopy_detail.png)

![Packaged lagoon](packaged-bowl_waterline.png)

![Native camera sequence](foliage-motion.webp)

The animation preserves43actual native frames and 13.125s timing.
Only samples3/21/40 from each before/after sequence were inspected. This is sparse mono
camera evidence, not full-rate gameplay, a flown arrival or a headset test.

Ten copied foliage materials blend60percent crown ellipsoid normal with the original leaf
normal. Per-instance inverse-transpose math handles nonuniform scaling. The original normal
contribution retains its two-sided sign; the radial field remains world-oriented. Original
nodes, non-normal outputs, opacity, textures, roughness and colours are unchanged. Geometry,
LODs and1,162placements remain exact. This is distinct from earlier rejected backface trials.

Only39leaf bindings and1sea binding change across593actor records. The dependent Reflection10
cube is baked offline and its capture actor removed. The copied water graph changes only
that texture pointer; all parameters exact. Accepted cliff/dry shore geometry,599submerged
stones, jetty, home and controls remain intact. Source ReefClusters01 and CrownLOD01 unchanged.
Native save23712/fresh19748 and additional output-audit24936 verify material graphs,
explicit alpha/AO/subsurface output bindings, all14new package hashes and world state.
The first preparation's invalid pin was inspected and its unreferenced partial recovered;
all ten final leaf materials compile without errors. No C++ or Blueprint changes.

Same-camera600frame editor ABAB GPU medians:21.55365/22.21110/21.85560/22.27855ms
(before/new/before/new),825draws. Mean+0.5402ms/+2.49percent. Retained as a visual improvement
with optimization OPEN; this editor view does not establish a90Hz or headset budget pass.
Packaged600frame GPU medians: leaf_close 12.1385 ms, canopy_detail 10.6814 ms, whole_island 9.2795 ms, bowl_waterline 8.8479 ms. Runtime capture is1600x900 D3D11/SM5 RTX3070 mono.

Both launchers select `D:/SeaplaneVR-Builds/new-island-foliage-normals-1/archive/Windows`.
Previous ReefClusters archive remains. Source/cook/archive, startup and launcher dry runs
pass; 116protected hashes and7unrelated edits exact.
Map SHA `4c5f6026685922ef4c3b761a0cbe7ff952650af598483ee4b729a093bdb8bca9`. Package SHA `8793405a8ffacfacd1382f42b14f612b7e9106111ba851923707cdbb46ee16bb`.

Next: integrate the shelf transition and bright submerged stone tops, then inspect twig/LOD
continuity. The known arch water band remains unresolved. Final integrated played/headset
and user visual review remains open.

[Evidence](evidence-manifest.json), [preservation](preservation.json),
[authoring](../../../../artifacts/islands/island_02/foliage-normals-v001/AUTHORING.md).
