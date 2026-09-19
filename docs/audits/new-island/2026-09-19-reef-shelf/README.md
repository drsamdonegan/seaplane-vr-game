# ReefShelf01 — limestone beneath the lagoon

The clear shallows now reveal irregular stone groups, with open sand between them.
A cooler limestone material keeps the stones within the water's palette. The accepted
cliffs, trees, beach and jetty remain intact. This is another working art pass; the full
AAA environment goal remains active.

![Packaged shallow shelf](packaged-reef_close.png)

[Before](reef-before-close-1-reef_close.png) · [Matched revised view](reef-cool-close-1-reef_close.png)
· [Actual moving camera](shelf-motion.webp)

![Packaged lagoon and beach](packaged-reef_broad.png)

[Waterline view](packaged-bowl_waterline.png)

124 stones are partly embedded in the measured seabed, outside the central taxi and
turning areas. Four instanced groups add20,832 triangles before culling. Highest vertex
is0.688m below water, with at most0.278m exposed above the seabed. Existing terrain and
water collision remain unchanged; the stones are non-colliding peripheral dressing.
All589 previous observed actors are exact;593 now.1,162 plants and recent shore detail
are retained. Native shaders compile and fresh reopen verifies all placements/materials.

The first warm-white stone treatment was rejected. The retained shelf is still sparse
and rounded compared with the references. The reflection band and foliage card edges
remain open.42 actual moving frames are preserved;3 named samples were inspected.

Both launchers select `D:\SeaplaneVR-Builds\new-island-reef-shelf-1\archive\Windows`. The prior working archive remains available.
Full source/cook/archive and normal startup checks pass. Three600-frame GPU medians:
reef_close 5.4630ms, reef_broad 8.0420ms, bowl_waterline 8.6539ms. These are1600x900 D3D11/SM5 RTX3070 mono observations, not before/after
comparisons, played-arrival evidence or90Hz headset acceptance.
