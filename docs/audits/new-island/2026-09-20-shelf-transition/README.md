# Smoother lagoon shelf — working revision

The narrow central stripe beneath the shallow water came from a ridge and dip in the
seabed. A local geometry correction makes the sediment transition more continuous;
nearby stones and the water-depth texture now follow the corrected bed. The accepted
cliffs, dry beach, jetty, foliage and taxi corridor are preserved.

![Current packaged lagoon](packaged-reef_broad.png)

![Before](aaa33-fairing-before-reef-1-reef_close.png)

![After](aaa33-fairing-after-reef-1-reef_close.png)

Matched close and wide Unreal views show less of the central stripe. Actual triangle-edge
overlays and source profiles identified the fold; the section-boundary and slope-material
controls did not fix it. Their original settings were restored. Faint variation outside
the corrected area and angular stone silhouettes remain; this is progress, not AAA approval.

![Native camera sequence](shelf-motion.webp)

The animation retains 43 native camera frames and 13.417 seconds with
exact pixels/timing. Only samples 3/21/40 were inspected, compared with 3/21/39 from the
42-frame original sequence. This is sparse mono camera evidence, not played/stereo footage.

239 source vertices and 572 faces change within a bounded submerged patch; no added
triangles or actors. 71 of 599 stones move only vertically, preserving their exposure.
All imported triangles match the saved source, with normal packing error below 0.390
degrees and the beach color mask preserved. 36 paired protected collision controls stay
exact, and 100 local collision rays agree with the authored bed. All 593 actor records
are checked against the declared changes; tiny instance decomposition roundoff is recorded.

Saved in editor 924 and independently reopened in editor 18012. Both launchers select
`D:/SeaplaneVR-Builds/new-island-shelf-transition-1/archive/Windows`; the previous archive
remains available. Full source/cook/archive, startup and launcher checks pass.
131 protected file hashes and seven unrelated edits are exact.

Packaged 600-frame GPU medians: reef_close 5.6556 ms, reef_broad 8.2125 ms, beach_detail 6.23 ms. These are stationary 1600×900 D3D11/SM5
RTX3070 mono observations. No editor ABAB timing was run; no 90 Hz/headset claim follows.
Map SHA `41c2c58d2b3ff536b5ca648e531b34a34a781c5c410f66d41fc1048fb63b010e`. Package SHA `d82672aebab6a79b50e48f28f4d03048378c43bb35420ae4442c63fa8239e05f`.

Next: foliage twig/LOD continuity, then remaining shore/stone and arch-water details.
Final integrated played/headset and user visual review remain open.

[Evidence](evidence-manifest.json), [preservation](preservation.json),
[authoring](../../../../artifacts/islands/island_02/shelf-transition-v001/AUTHORING.md).
