# LeafShade01 — deeper branch shading and matching water

The distant tree crowns now have subtle shading between overlapping leaves. The lagoon's
static reflection matches the corrected foliage. This is progress toward the references;
the whole AAA environment remains active and unaccepted.

![Current packaged canopy](packaged-canopy_detail.png)

The final AO bake uses the existing projected branch geometry and a 0.075 sampling radius,
below the 0.09 gap between source atlas tiles. The first 0.12-radius version could sample a
neighbouring tile and was corrected before delivery. Its original recipe's gutter claim
was incorrect; the original source/output/build are retained as intermediate evidence.
The backface-normal trial was also rejected. Five saved backface materials are unassigned.

Four copied mature-tree far materials / 18 slots use source AO at 0.65 strength; near leaves,
small plants, original alpha/normal/roughness and all geometry/roots remain unchanged.
The refreshed static cube uses the same lagoon-only water logic; no per-frame capture.
All 584 actors / 1,162 plants and protected light and beach fields verified after save and fresh open.

![Current packaged lagoon](packaged-water_detail.png)

[Packaged beach](packaged-beach_to_water.png), [overhead](packaged-lagoon_overhead.png),
[preservation](preservation.json), [raw evidence](evidence-manifest.json),
[initial motion comparison](motion.json) and [corrected final motion](leaf-final-candidate-motion.webp).
The final sequence retains 38 frames with samples 3 / 24 / 37 inspected. The exports preserve exact source pixels
and intervals; see the manifest for individually inspected samples. Sparse captures are
not a full-rate shimmer/pop or stereo pass.

Map `1904d1f1a8f4b62a222ca8add45a84a26cb35fe0d2b7dfe0851032c7ad058825`; save PID 448, fresh PID 6840. Native source/asset
hashes and rollback are in the versioned leaf-shade-v001 authoring directory.
320 prior protected files exact; only map and two launcher selectors
declared changes. Seven unrelated edits preserved. The archive contains 494
raw evidence entries; 31 native/package images were actually viewed.

Both launchers select `D:\SeaplaneVR-Builds\new-island-leaf-shade-2\archive\Windows`. Full source/cook/archive verification passes
after runtime review; package receipt SHA `4a5731fe474277dea773e69b59d44938e040c2c02ca40c8ab976f20d6ab833c1`.
Four packaged camera pairs / 600-frame CSVs and normal startup pass. GPU medians: canopy_detail 10.2452ms, lagoon_overhead 9.8652ms, beach_to_water 10.6880ms, water_detail 9.1464ms.
Initial editor AO ABAB changes: -0.01135 / +0.00495ms at 824 draws; the corrected AO uses the same
shader operations. These are mono RTX 3070 diagnostics; VR 90Hz and flown arrival remain unverified.

The canopy still needs reference-led visual iteration. Beach/jetty close detail and faceted
barrel ends are next. Static reflection misses moving actors, parallax is approximate,
and a smooth distant arch-water strip remains. No final user/gameplay/headset acceptance.
